from django.shortcuts import render,redirect,get_object_or_404
from django.db.models import Q
from django.contrib.auth.models import User
from finder.models import (
    UserProfile,
    ProviderProfile,
    Booking,
    ServiceCategory,
    Complaint,PricingPolicy
)
from .decorators import admin_required
from django.contrib import messages
from django.db.models import Count,Avg

@admin_required
def dashboard_home(request):

    total_users = User.objects.count()

    total_customers = UserProfile.objects.filter(
        role="customer"
    ).count()

    total_providers = UserProfile.objects.filter(
        role="provider"
    ).count()

    pending_providers = ProviderProfile.objects.filter(
        approval_status="pending"
    ).count()

    total_bookings = Booking.objects.count()

    completed_bookings = Booking.objects.filter(
        status="completed"
    ).count()

    open_complaints = Complaint.objects.filter(
    status="open"
    ).count()

    total_categories = ServiceCategory.objects.count()

    average_rating = ProviderProfile.objects.aggregate(
        Avg("rating_average")
    )["rating_average__avg"] or 0

    average_rating = round(average_rating, 1)

    recent_bookings = Booking.objects.select_related(
        "customer",
        "provider"
    ).order_by("-created_at")[:5]

    context = {
        "total_users": total_users,
        "total_customers": total_customers,
        "total_providers": total_providers,
        "pending_providers": pending_providers,
        "total_bookings": total_bookings,
        "completed_bookings": completed_bookings,
        "total_categories": total_categories,
        "average_rating": average_rating,
        "open_complaints":open_complaints,
        "recent_bookings": recent_bookings,
    }

    return render(request, "dashboard/home.html", context)

@admin_required
def provider_list(request):

    providers = ProviderProfile.objects.select_related('user').all()

    return render(request,
                  "dashboard/providers.html",
                  {"providers": providers})


@admin_required
def provider_detail(request, id):

    provider = get_object_or_404(
        ProviderProfile.objects.select_related("user", "profession"),
        id=id
    )

    return render(
        request,
        "dashboard/provider_detail.html",
        {
            "provider": provider
        }
    )


@admin_required
def approve_provider(request, id):
    provider = get_object_or_404(ProviderProfile, id=id)

    provider.approval_status = "approved"
    provider.save()

    return redirect("dashboard:provider_list")


@admin_required
def reject_provider(request, id):
    provider = get_object_or_404(ProviderProfile, id=id)

    provider.approval_status = "rejected"
    provider.save()

    return redirect("dashboard:provider_list")

@admin_required
def user_list(request):

    users = UserProfile.objects.select_related("user").all()

    # Search
    search = request.GET.get("search", "").strip()
    if search:
        users = users.filter(
            Q(user__username__icontains=search) |
            Q(name__icontains=search)
        )

    # Role Filter
    role = request.GET.get("role")
    if role and role != "all":
        users = users.filter(role=role)

    # Status Filter
    status = request.GET.get("status")
    if status == "active":
        users = users.filter(is_blocked=False)

    elif status == "blocked":
        users = users.filter(is_blocked=True)

    return render(request, "dashboard/users.html", {
        "users": users,
        "search": search,
        "role": role,
        "status": status,
    })

@admin_required
def user_detail(request, id):

    user_profile = get_object_or_404(UserProfile, id=id)

    # If provider, redirect to provider details
    if user_profile.role == "provider":

        provider = get_object_or_404(
            ProviderProfile,
            user=user_profile.user
        )

        return redirect("dashboard:provider_detail", provider.id)

    # Otherwise show customer details
    return render(
        request,
        "dashboard/customer_detail.html",
        {
            "user_profile": user_profile
        }
    )


@admin_required
def block_user(request, id):
    user = get_object_or_404(UserProfile, id=id)
    user.is_blocked = True
    user.save()
    return redirect("dashboard:user_list")


@admin_required
def unblock_user(request, id):
    user = get_object_or_404(UserProfile, id=id)
    user.is_blocked = False
    user.save()
    return redirect("dashboard:user_list")

@admin_required
def category_list(request):

    categories = ServiceCategory.objects.annotate(
        provider_count=Count("providers")
    )

    return render(request, "dashboard/categories.html", {
        "categories": categories
    })


@admin_required
def add_category(request):
    if request.method == "POST":
        name = request.POST.get("name")

        if name:
            ServiceCategory.objects.create(name=name)
            messages.success(request, "Category added successfully")
            return redirect("dashboard:category_list")

    return render(request, "dashboard/add_category.html")


@admin_required
def edit_category(request, id):
    category = get_object_or_404(ServiceCategory, id=id)

    if request.method == "POST":
        category.name = request.POST.get("name")
        category.save()
        messages.success(request, "Category updated")
        return redirect("dashboard:category_list")

    return render(request, "dashboard/edit_category.html", {
        "category": category
    })


@admin_required
def delete_category(request, id):
    category = get_object_or_404(ServiceCategory, id=id)
    category.delete()
    messages.success(request, "Category deleted")
    return redirect("dashboard:category_list")


@admin_required
def admin_bookings(request):

    bookings = Booking.objects.select_related(
        'customer', 'provider', 'service'
    ).order_by('-created_at')

    return render(request, "dashboard/bookings.html", {
        "bookings": bookings
    })


@admin_required
def admin_cancel_booking(request, id):

    booking = get_object_or_404(Booking, id=id)

    if booking.status not in ["completed", "cancelled"]:
        booking.status = "cancelled"
        booking.save()
        messages.success(request, "Booking cancelled by admin")

    return redirect("dashboard:admin_bookings")


def complaint_list(request):
    complaints = Complaint.objects.select_related('booking', 'raised_by').order_by('-created_at')
    
    return render(request, 'dashboard/complaints.html', {
        'complaints': complaints
    })

def complaint_detail(request, id):
    complaint = get_object_or_404(Complaint, id=id)
    
    if request.method == "POST":
        complaint.status = request.POST.get('status')
        complaint.save()
        return redirect('complaint_list')

    return render(request, 'dashboard/complaint_detail.html', {
        'complaint': complaint
    })


from finder.models import Review

@admin_required
def admin_reviews(request):
    reviews = Review.objects.select_related(
        'provider', 'customer'
    ).order_by('-created_at')

    return render(request, "dashboard/reviews.html", {
        "reviews": reviews
    })


@admin_required
def pricing_list(request):
    policies = PricingPolicy.objects.select_related("category").all()

    return render(request, "dashboard/pricing.html", {
        "policies": policies
    })


@admin_required
def add_pricing(request):
    categories = ServiceCategory.objects.all()

    if request.method == "POST":
        category_id = request.POST.get("category")
        commission = request.POST.get("commission")
        fee = request.POST.get("fee")

        PricingPolicy.objects.create(
            category_id=category_id,
            commission_percentage=commission,
            platform_fee=fee
        )

        return redirect("dashboard:pricing_list")

    return render(request, "dashboard/add_pricing.html", {
        "categories": categories
    })


@admin_required
def edit_pricing(request, id):
    policy = get_object_or_404(PricingPolicy, id=id)
    categories = ServiceCategory.objects.all()

    if request.method == "POST":
        policy.category_id = request.POST.get("category")
        policy.commission_percentage = request.POST.get("commission")
        policy.platform_fee = request.POST.get("fee")
        policy.save()

        return redirect("dashboard:pricing_list")

    return render(request, "dashboard/edit_pricing.html", {
        "policy": policy,
        "categories": categories
    })


@admin_required
def delete_pricing(request, id):
    policy = get_object_or_404(PricingPolicy, id=id)
    policy.delete()
    return redirect("dashboard:pricing_list")