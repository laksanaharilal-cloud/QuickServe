from django.contrib import admin
from .models import (
    Service,
    Booking,
    Address,
    Notification,
    UserProfile,
    ProviderProfile,
    BookingStatusHistory,
    Review,
    Complaint,
    WorkImage
)


# ---------- USER PROFILE ----------
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "name", "phone", "role")
    search_fields = ("user__username", "name", "phone")
    list_filter = ("role",)


# ---------- PROVIDER PROFILE ----------
@admin.register(ProviderProfile)
class ProviderProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "service_area")
    search_fields = ("user__username",)


# ---------- SERVICE ----------
@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "provider", "category", "base_price")
    search_fields = ("title", "category")
    list_filter = ("category",)


# ---------- BOOKING ----------
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "customer",
        "provider",
        "service",
        "status",
        "booking_date",
    )
    list_filter = ("status", "booking_date")
    search_fields = ("customer__username", "provider__username")


# ---------- ADDRESS ----------
@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ("user", "city", "state")
    search_fields = ("user__username", "city")


# ---------- NOTIFICATION ----------
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("user", "message", "created_at")


# ---------- BOOKING HISTORY ----------
@admin.register(BookingStatusHistory)
class BookingStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ("booking", "status", "updated_by", "updated_at")


# ---------- REVIEW ----------
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("booking", "rating", "created_at")


# ---------- COMPLAINT ----------
@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ("booking", "raised_by",'status', "created_at")
    list_filter=('status',)
    search_fields=('raised_by__username',)

@admin.register(WorkImage)
class WorkImageAdmin(admin.ModelAdmin):
    list_display=("provider","image","description","uploaded_at")