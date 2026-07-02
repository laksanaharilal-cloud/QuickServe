from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    ROLE_CHOICES = [
        ('customer', 'Customer'),
        ('provider', 'Provider'),
        ('admin', 'Admin'),
    ]

    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15,unique=True,null=True,blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    is_blocked=models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username

class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    address_line = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=20)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_default = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.address_line}, {self.city} - {self.user.username}"
    

class ProviderProfile(models.Model):

    user = models.OneToOneField(User, on_delete=models.CASCADE)

    profession = models.ForeignKey(
        "ServiceCategory",
        on_delete=models.SET_NULL,
        null=True,
        related_name="providers"
    )

    id_proof = models.ImageField(upload_to='id_proofs/')
    profile_photo = models.ImageField(upload_to='profile_photos/')

    service_description = models.TextField()
    service_area = models.CharField(max_length=200)

    APPROVAL_STATUS = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    approval_status = models.CharField(
        max_length=10,
        choices=APPROVAL_STATUS,
        default='pending'
    )

    is_verified = models.BooleanField(default=False)
    rating_average = models.FloatField(default=0)
    total_completed_jobs = models.IntegerField(default=0)

    def __str__(self):
        return self.user.username
    

class ServiceCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)

    description = models.TextField(blank=True)

    image = models.ImageField(
        upload_to="category_images/",
        blank=True,
        null=True
    )

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name
    


class Service(models.Model):

    PRICE_TYPE_CHOICES = [
        ('fixed', 'Fixed'),
        ('hourly', 'Hourly'),
    ]

    provider = models.ForeignKey(
        ProviderProfile,
        on_delete=models.CASCADE,
        related_name='services'
    )

    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.CASCADE
    )

    title = models.CharField(max_length=200)
    description = models.TextField()

    base_price = models.DecimalField(max_digits=10, decimal_places=2)

    price_type = models.CharField(
        max_length=10,
        choices=PRICE_TYPE_CHOICES
    )

    service_area = models.CharField(max_length=255)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    
class AvailabilitySchedule(models.Model):

    DAY_CHOICES = [
        ('mon', 'Monday'),
        ('tue', 'Tuesday'),
        ('wed', 'Wednesday'),
        ('thu', 'Thursday'),
        ('fri', 'Friday'),
        ('sat', 'Saturday'),
        ('sun', 'Sunday'),
    ]

    provider = models.ForeignKey(
        ProviderProfile,
        on_delete=models.CASCADE,
        related_name='availability'
    )

    day_of_week = models.CharField(
        max_length=3,
        choices=DAY_CHOICES
    )

    start_time = models.TimeField()
    end_time = models.TimeField()

    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.provider.user.username} - {self.day_of_week}"
    

class Booking(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='customer_bookings')
    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE,related_name="provider_bookings")
    service = models.ForeignKey(Service, on_delete=models.CASCADE,related_name="service_bookings")
    address = models.ForeignKey(Address, on_delete=models.CASCADE)

    booking_date = models.DateField()
    booking_time = models.TimeField()

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    total_amount = models.DecimalField(max_digits=10, decimal_places=2)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Booking #{self.id}"
    

class BookingStatusHistory(models.Model):

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='status_history')

    status = models.CharField(max_length=20)

    updated_at = models.DateTimeField(auto_now_add=True)

    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

class Review(models.Model):

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE)

    customer = models.ForeignKey(User, on_delete=models.CASCADE)
    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE)

    rating = models.PositiveIntegerField()
    review_text = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)


class Complaint(models.Model):

    STATUS_CHOICES = [
        ('open', 'Open'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected'),
    ]

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE)

    raised_by = models.ForeignKey(User, on_delete=models.CASCADE)

    description = models.TextField()

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')

    created_at = models.DateTimeField(auto_now_add=True)


class PricingPolicy(models.Model):

    category = models.ForeignKey(ServiceCategory, on_delete=models.CASCADE)

    commission_percentage = models.DecimalField(max_digits=5, decimal_places=2)

    platform_fee = models.DecimalField(max_digits=10, decimal_places=2)


class Notification(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    message=models.TextField()
    booking=models.ForeignKey(Booking,on_delete=models.CASCADE,null=True,blank=True)
    is_read=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)

class WorkImage(models.Model):
    provider = models.ForeignKey(
        ProviderProfile,
        on_delete=models.CASCADE,
        related_name='work_images'
    )

    image = models.ImageField(upload_to='provider_work/')
    
    image_type = models.CharField(
        max_length=10,
        choices=[('before', 'Before'), ('after', 'After')],
        default='before'
    )

    description = models.CharField(max_length=255, blank=True)
    uploaded_at=models.DateTimeField(auto_now_add=True)