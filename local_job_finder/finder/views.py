from django.shortcuts import render,redirect
from django.http import HttpResponse
from .forms import CustomerRegistration,ProviderRegisterationForm,ServiceForm,BookingForm,AddressForm,ReviewForm,ComplaintForm,ProfileEditForm,ProviderProfileForm,UserEditForm,AvailabilityForm,WorkImageForm
from .models import UserProfile,ProviderProfile,Service,ServiceCategory,Booking,BookingStatusHistory,Review,Complaint,Notification,Address,PricingPolicy,AvailabilitySchedule,WorkImage
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Avg,Count  ###aggregation tools- help calculate averages
from django.contrib import messages
from django.http import JsonResponse
from .utils import generate_time_slots
from datetime import datetime
from django.db.models.functions import TruncMonth
import json 

def home(request):
    categories = ServiceCategory.objects.filter(is_active=True)

    return render(request, "home.html", {
        "categories": categories
    })

def customer_register(request):
    if request.method=="POST":
        form=CustomerRegistration(request.POST)

        if form.is_valid():
            user=form.save()

            UserProfile.objects.create(
                user=user,
                name=form.cleaned_data['name'], #cleaned_data contains validated form input values
                phone=form.cleaned_data['phone'], #we retrieve the name and phone entered in the form
                role="customer"
            )
            return redirect("user_login")
    
    else:
        form=CustomerRegistration()

    return render(request,"customer_register.html",{"form":form})

def provider_register(request):

    if request.method == "POST":
        user_form = ProviderRegisterationForm(request.POST)
        profile_form = ProviderProfileForm(
            request.POST,
            request.FILES
        )

        if user_form.is_valid() and profile_form.is_valid():

            # create user
            user = user_form.save()

            # create role profile
            UserProfile.objects.create(
                user=user,
                role="provider"
            )

            # create provider profile
            provider = profile_form.save(commit=False)
            provider.user = user
            provider.save()

            return redirect("user_login")

    else:
        user_form = ProviderRegisterationForm()
        profile_form = ProviderProfileForm()

    return render(request, "provider_register.html", {
        "user_form": user_form,
        "profile_form": profile_form
    })

def user_login(request):

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        # ❌ INVALID LOGIN
        if user is None:
            messages.error(request, "Invalid username or password")
            return redirect("user_login")

        # ✅ LOGIN SUCCESS
        login(request, user)
        messages.get_messages(request)

        # 🚨 BLOCK CHECK (ADDED HERE)
        if hasattr(user, "userprofile") and user.userprofile.is_blocked:
            messages.error(request, "Your account is blocked")
            logout(request)   # important!
            return redirect("user_login")

        # ===============================
        # ADMIN / DASHBOARD LOGIN
        # ===============================
        if user.is_superuser:
            return redirect("/admin/")  # Django default admin

        if user.is_staff:
            return redirect("dashboard:dashboard_home")  # your dashboard app

        # ===============================
        # CUSTOMER / PROVIDER LOGIN
        # ===============================
        try:
            profile = UserProfile.objects.get(user=user)
        except UserProfile.DoesNotExist:
            messages.error(request, "User profile not found")
            return redirect("user_login")

        # CUSTOMER
        if profile.role == "customer":
            return redirect("customer_dashboard")

        # PROVIDER
        elif profile.role == "provider":
            provider = ProviderProfile.objects.get(user=user)

            if provider.approval_status != "approved":
                messages.error(request, "Account not approved yet")
                logout(request)
                return redirect("user_login")

            return redirect("provider_dashboard")

    return render(request, "login.html",{
        "hide_global_messages":True,
    })

@login_required
def edit_profile(request):

    user = request.user
    profile = UserProfile.objects.get(user=user)

    if request.method == "POST":
        user_form = UserEditForm(request.POST, instance=user)
        profile_form = ProfileEditForm(request.POST, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect("customer_dashboard")

    else:
        user_form = UserEditForm(instance=user)
        profile_form = ProfileEditForm(instance=profile)

    return render(request, "edit_profile.html", {
        "user_form": user_form,
        "profile_form": profile_form
    })

def provider_profile(request,provider_id):

    provider = get_object_or_404(
        ProviderProfile,
        id=provider_id,
        approval_status='approved'   # only approved providers visible
    )

    reviews=Review.objects.filter(
        provider=provider
    ).order_by('created_at')

    work_images=provider.work_images.all()

    return render(request, "provider_profile.html", {
        "provider": provider,
        "reviews":reviews,
        "work_images":work_images
    })
@login_required
def customer_dashboard(request):

    profile = UserProfile.objects.get(user=request.user)

    return render(request,"customer_dashboard.html",{
        "profile": profile
    })


@login_required
def provider_dashboard(request):

    provider = ProviderProfile.objects.get(user=request.user)
    # Redirect provider to add their first service
    if not provider.services.exists():
        messages.info(
            request,
            "Welcome! Please add your first service before customers can receive bookings."
        )
        return redirect("add_service")
    bookings = Booking.objects.filter(provider=provider)

    notifications = Notification.objects.filter(
        user=request.user,
        is_read=False
    ).order_by('-created_at')

    # =========================
    # 💰 EARNINGS CALCULATION
    # =========================
    completed_bookings = bookings.filter(status="completed")

    total_earnings = sum(
        b.total_amount for b in completed_bookings
    )

    # =========================
    # 📊 MONTHLY BOOKINGS
    # =========================
    monthly_data = bookings.annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        count=Count('id')
    ).order_by('month')

    months = []
    counts = []

    for item in monthly_data:
        months.append(item['month'].strftime("%b"))
        counts.append(item['count'])

    # =========================
    # CONTEXT
    # =========================
    context = {
        "provider": provider,
        "notifications": notifications,

        "total_bookings": bookings.count(),
        "pending_jobs": bookings.filter(status="pending").count(),
        "accepted_jobs": bookings.filter(status="accepted").count(),
        "completed_jobs": bookings.filter(status="completed").count(),

        "recent_bookings": bookings.order_by('-created_at')[:5],

        # 🔥 NEW DATA
        "total_earnings": total_earnings,
        "months": json.dumps(months),   
        "counts": json.dumps(counts),
    }
    return render(request, "provider_dashboard.html", context)

@login_required
def edit_provider_profile(request):

    provider = ProviderProfile.objects.get(user=request.user)

    if request.method == "POST":
        form = ProviderProfileForm(
            request.POST,
            request.FILES,
            instance=provider
        )

        if form.is_valid():
            form.save()
            return redirect("provider_dashboard")

    else:
        form = ProviderProfileForm(instance=provider)

    return render(request, "edit_provider_profile.html", {
        "form": form
    })

@login_required
def add_service(request):
    provider = ProviderProfile.objects.get(user=request.user)

    # Allow only one service per provider
    if Service.objects.filter(provider=provider).exists():
        messages.info(request, "You already have a service. Please edit it instead.")
        return redirect("my_services")

    # Provider must choose a profession first
    if not provider.profession:
        messages.error(request, "Please select your profession in Edit Profile first.")
        return redirect("edit_provider_profile")

    if request.method == "POST":
        form = ServiceForm(request.POST)

        if form.is_valid():
            service = form.save(commit=False)
            service.provider = provider
            service.category = provider.profession
            service.save()

            messages.success(request, "Service added successfully.")
            return redirect("my_services")

    else:
        form = ServiceForm()

    return render(request, "add_service.html", {
        "form": form
    })
    

def service_list(request):

    services = Service.objects.filter(is_active=True)
    categories = ServiceCategory.objects.filter(is_active=True)

    category_id = request.GET.get("category", "").strip()
    location = request.GET.get("location", "").strip()

    if category_id:
        services = services.filter(category_id=category_id)

    if location:
        services = services.filter(service_area__icontains=location)

    services = services.select_related(
        'provider', 'category'
    ).order_by(
        '-provider__rating_average',
        '-provider__total_completed_jobs'
    )   #services are ranked dynamically based on provider performance using 
        #using average rating and completed jobs
        #rated providers appear first and new providers later
    context = {
        "services": services,
        "categories": categories,
    }

    return render(request, "service_list.html", context)

@login_required
def book_service(request, service_id):

    service = get_object_or_404(Service, id=service_id)
    provider = service.provider

    if request.method == "POST":
        form = BookingForm(request.POST, user=request.user)
        print(request.POST)
        if form.is_valid():

            # 🔴 STEP 1: Get selected date & time
            selected_date = form.cleaned_data['booking_date']
            selected_time_str = request.POST.get("booking_time")

            if not selected_time_str:
                messages.error(request, "Please select a time slot")

                return render(request, "book_service.html", {
                    "form": form,
                    "service": service,
                    "hide_global_messages":True,
                })

            selected_time = datetime.strptime(selected_time_str, "%H:%M").time()

            # 🔴 STEP 2: Convert to day (mon, tue...)
            day = selected_date.strftime('%a').lower()[:3]

            # 🔴 STEP 3: Check provider availability
            availability = AvailabilitySchedule.objects.filter(
                provider=provider,
                day_of_week=day,
                start_time__lte=selected_time,
                end_time__gte=selected_time,
                is_available=True
            )

            if not availability.exists():
                messages.error(request, "Provider not available at this time")
                return render(request, "book_service.html", {
                    "form": form,
                    "service": service,
                    "hide_global_messages":True,
                })

            # 🔴 STEP 4: Prevent double booking
            existing = Booking.objects.filter(
                provider=provider,
                booking_date=selected_date,
                booking_time=selected_time
            )

            if existing.exists():
                messages.error(request, "Time slot already booked")
                return render(request, "book_service.html", {
                    "form": form,
                    "service": service,
                    "hide_global_messages":True,
                })
            
            # ✅ CREATE BOOKING
            booking = form.save(commit=False)
            booking.booking_time = selected_time
            booking.customer = request.user
            booking.service = service
            booking.provider = provider

            #Booking time
            # booking_time = request.POST.get("booking_time")

            # if not booking_time:
            #     messages.error(request, "Please select a time slot")
            #     return redirect("book_service", service_id=service.id)

            # booking.booking_time = booking_time
            # 💰 Pricing logic
            policy = PricingPolicy.objects.get(category=service.category)

            commission = (policy.commission_percentage / 100) * service.base_price
            customer_total = service.base_price + policy.platform_fee
            provider_earnings = service.base_price - commission

            booking.total_amount = customer_total

            # optional fields (only if you added in model)
            booking.commission = commission
            booking.provider_earnings = provider_earnings

            booking.save()

            # 📌 History
            BookingStatusHistory.objects.create(
                booking=booking,
                status="pending",
                updated_by=request.user
            )

            # 🔔 Notification
            Notification.objects.create(
                user=provider.user,
                message=f"{request.user.username} booked {service.title}",
                booking=booking
            )

            return redirect("booking_history", booking_id=booking.id)

    else:
        form = BookingForm(user=request.user)

    return render(request, "book_service.html", {
        "form": form,
        "service": service,
        "hide_global_messages":True,
    })

@login_required
def customer_booking(request):
    bookings=Booking.objects.filter(
        customer=request.user
    ).prefetch_related('review').order_by('created_at')

    return render(request,"customer_booking.html",{
        "bookings":bookings
    })

@login_required
def my_services(request):
    provider = ProviderProfile.objects.get(user=request.user)

    services = Service.objects.filter(
        provider=provider
    ).order_by("-created_at")

    return render(request, "my_services.html", {
        "services": services
    })

def booking_detail(request, id):
    booking = get_object_or_404(
        Booking,
        id=id,
        provider__user=request.user   # 🔒 only that provider can access
    )

    return render(request, "booking_detail.html", {
        "booking": booking
    })

def edit_service(request, service_id):

    provider = get_object_or_404(
        ProviderProfile,
        user=request.user
    )

    service = get_object_or_404(
        Service,
        id=service_id,
        provider=provider
    )

    if request.method == "POST":

        form = ServiceForm(
            request.POST,
            instance=service
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Service updated successfully."
            )

            return redirect("my_services")

    else:
        form = ServiceForm(instance=service)

    return render(
        request,
        "edit_service.html",
        {
            "form": form
        }
    )

def delete_service(request, service_id):

    provider = get_object_or_404(
        ProviderProfile,
        user=request.user
    )

    service = get_object_or_404(
        Service,
        id=service_id,
        provider=provider
    )

    if request.method == "POST":

        service.delete()

        messages.success(
            request,
            "Service deleted successfully."
        )

        return redirect("my_services")

    return render(
        request,
        "delete_service.html",
        {
            "service": service
        }
    )
# @login_required
# def update_booking_status(request, id, status):

#     booking = get_object_or_404(
#         Booking,
#         id=id,
#         provider__user=request.user
#     )

#     booking.status = status
#     booking.save()


#     return redirect('booking_detail', id=booking.id)

def mark_notification_read(request, id):
    notification = get_object_or_404(Notification, id=id, user=request.user)
    notification.is_read = True
    notification.save()
    return redirect('provider_dashboard')

@login_required
def add_address(request):
    if request.method=="POST":
        form=AddressForm(request.POST)

        if form.is_valid():
            address=form.save(commit=False)
            address.user=request.user  #user cannot choose owner
            address.save()

            return redirect("address_list")
        
    else:
        form=AddressForm()

    return render(request,"add_address.html",{"form":form})

@login_required
def address_list(request):
    addresses = Address.objects.filter(user=request.user).order_by('is_default')

    return render(request, "address_list.html", {
        "addresses": addresses
    })

@login_required
def edit_address(request, id):

    address = get_object_or_404(
        Address,
        id=id,
        user=request.user
    )

    if request.method == "POST":
        form = AddressForm(request.POST, instance=address)

        if form.is_valid():
            form.save()
            return redirect("address_list")

    else:
        form = AddressForm(instance=address)

    return render(request, "add_address.html", {
        "form": form,
        "edit_mode": True
    })

@login_required
def delete_address(request, id):
    address = get_object_or_404(
        Address,
        id=id,
        user=request.user
    )

    address.delete()
    return redirect("address_list")

@login_required
def provider_bookings(request):
    provider=ProviderProfile.objects.get(user=request.user)

    status = request.GET.get("status")

    bookings = Booking.objects.filter(provider=provider)

    if status:
        bookings = bookings.filter(status=status)

    bookings = bookings.order_by("-created_at")
    return render(request,"provider_bookings.html",{
        "bookings":bookings
    })

@login_required
def cancel_booking(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        customer=request.user
    )

    # allow cancel only if not completed
    if booking.status not in ['completed', 'cancelled']:
        booking.status = 'cancelled'
        booking.save()

    Notification.objects.create(
        user=booking.provider.user,
        message=f"{request.user.username} cancelled the booking for {booking.service.title}",
        booking=booking
    )

    return redirect('booking_history', booking_id=booking.id)

@login_required
def update_booking_status(request, id, status):
    provider = get_object_or_404(ProviderProfile, user=request.user)

    booking = get_object_or_404(
        Booking,
        id=id,
        provider=provider
    )

    # Save old status if needed (optional)
    old_status = booking.status

    # Update booking
    booking.status = status
    booking.save()

    # Save history
    BookingStatusHistory.objects.create(
        booking=booking,
        status=status,
        updated_by=request.user  # who made the change
        # updated_at is automatic
    )

    return redirect("provider_bookings")

def booking_history(request, booking_id):

    booking = get_object_or_404(Booking, id=booking_id)

    history = booking.status_history.all().order_by('updated_at')
    print("History Count:",history.count())
    context = {
        "booking": booking,
        "history": history
    }

    return render(request, "booking_history.html", context)

def submit_review(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, customer=request.user, status='completed')

    # Check if review already exists
    if hasattr(booking, 'review'):
        return redirect('booking_history',booking_id=booking.id)  # Or show a message

    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.booking = booking
            review.customer = request.user
            review.provider = booking.provider
            review.save()
            # --- UPDATE PROVIDER RATING AUTOMATICALLY ---

            # --- UPDATE PROVIDER RATING AUTOMATICALLY ---

            provider = booking.provider

            stats = Review.objects.filter(
                provider=provider
            ).aggregate(
                avg_rating=Avg('rating'),
                total_reviews=Count('id')
            )

            provider.rating_average = stats['avg_rating'] or 0
            provider.total_completed_jobs = stats['total_reviews']                
            provider.save()
            return redirect('booking_history',booking_id=booking.id)  # or wherever you want
    else:
        form = ReviewForm()

    return render(request, "submit_review.html", {"form": form, "booking": booking})




@login_required
def submit_complaint(request, booking_id):

    print("Logged user:",request.user)
    print("Booking ID:",booking_id)
    booking = get_object_or_404(
        Booking,
        id=booking_id,
        customer=request.user
    )

    if request.method == "POST":

        form = ComplaintForm(request.POST)

        if form.is_valid():

            complaint = form.save(commit=False)

            complaint.booking = booking
            complaint.raised_by = request.user

            complaint.save()

            return redirect("booking_history", booking.id)

    else:
        form = ComplaintForm()

    context = {
        "form": form,
        "booking": booking
    }

    return render(request, "submit_complaint.html", context)


@login_required
def provider_availability(request):

    provider = request.user.providerprofile
    schedules = AvailabilitySchedule.objects.filter(provider=provider)

    if request.method == "POST":
        form = AvailabilityForm(request.POST)

        if form.is_valid():
            availability = form.save(commit=False)
            availability.provider = provider
            availability.save()
            return redirect("provider_availability")

    else:
        form = AvailabilityForm()

    return render(request, "availability.html", {
        "form": form,
        "schedules": schedules
    })

@login_required
def edit_availability(request, id):

    provider = request.user.providerprofile
    availability = get_object_or_404(
        AvailabilitySchedule,
        id=id,
        provider=provider
    )

    if request.method == "POST":
        form = AvailabilityForm(request.POST, instance=availability)

        if form.is_valid():
            form.save()
            return redirect("provider_availability")

    else:
        form = AvailabilityForm(instance=availability)

    return render(request, "provider/edit_availability.html", {
        "form": form
    })

@login_required
def delete_availability(request, id):

    provider = request.user.providerprofile
    availability = get_object_or_404(
        AvailabilitySchedule,
        id=id,
        provider=provider
    )

    availability.delete()
    return redirect("provider_availability")

@login_required
def get_available_slots(request, service_id):

    date_str = request.GET.get("date")
    selected_date = datetime.strptime(date_str, "%Y-%m-%d").date()

    service = Service.objects.get(id=service_id)
    provider = service.provider

    day = selected_date.strftime('%a').lower()[:3]

    availability = AvailabilitySchedule.objects.filter(
        provider=provider,
        day_of_week=day,
        is_available=True
    ).first()

    if not availability:
        return JsonResponse({"slots": []})

    # 🔥 generate slots
    slots = generate_time_slots(
        availability.start_time,
        availability.end_time
    )

    # 🔥 remove booked slots
    booked = Booking.objects.filter(
        provider=provider,
        booking_date=selected_date
    ).values_list("booking_time", flat=True)

    available_slots = [
        s.strftime("%H:%M") for s in slots if s not in booked
    ]

    return JsonResponse({"slots": available_slots})


@login_required
def upload_work_image(request):
    provider = ProviderProfile.objects.get(user=request.user)

    if request.method == "POST":
        files = request.FILES.getlist('image')   # 🔥 multiple files
        description = request.POST.get('description')

        for file in files:
            WorkImage.objects.create(
                provider=provider,
                image=file,
                description=description
            )

        return redirect("upload_work_image")

    return render(request, "upload_work.html",{"provider":provider})


@login_required
def delete_work_image(request, id):
    image = get_object_or_404(WorkImage, id=id)
    # security check
    if image.provider.user != request.user:
        return redirect("provider_dashboard")

    image.delete()
    return redirect("provider_dashboard")


@login_required
def edit_work_image(request, id):
    image = get_object_or_404(WorkImage, id=id)

    # 🔒 Security check
    if image.provider.user != request.user:
        return redirect("provider_dashboard")

    if request.method == "POST":
        description = request.POST.get("description")
        image.description = description
        image.save()
        return redirect("upload_work")

    return render(request, "edit_work_image.html", {
        "image": image
    })