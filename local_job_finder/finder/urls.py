from django.urls import path
from .views import *

urlpatterns = [
    path("", home, name="home"),
    path("register/customer",customer_register,name="customer_register"),
    path("register/provider",provider_register,name="provider_register"),
    path("login/",user_login,name="user_login"),
    path('edit-profile',edit_profile,name="edit_profile"),
    path('provider/edit-profile/',edit_provider_profile,name="edit_provider_profile"),
    path('provider/<int:provider_id>/',provider_profile,name="provider_profile"),
    path("customer-dashboard/",customer_dashboard, name="customer_dashboard"),
    path("provider-dashboard/",provider_dashboard, name="provider_dashboard"),
    path("provider/add-service/",add_service,name="add_service"),
    path("services/",service_list,name="service_list"),
    path("book-service/<int:service_id>/", book_service, name="book_service"),
    path('my-bookings/',customer_booking,name='customer_booking'),
    path('notification/read/<int:id>/',mark_notification_read,name="mark_notification_read"),
    path("add-address/",add_address,name="add_address"),
    path('address-list/',address_list,name='address_list'),
    path('edit-address/<int:id>/',edit_address,name='edit_address'),
    path('delete-address/<int:id>/',delete_address,name='delete_address'),
    path("provider/bookings/",provider_bookings,name="provider_bookings"),
    path("booking/<int:booking_id>/history/",booking_history,name="booking_history"),
    path("review/<int:booking_id>/",submit_review, name="submit_review"),
    path("complaint/<int:booking_id>/",submit_complaint,name="submit_complaint"),
    path('booking/cancel/<int:booking_id>/',cancel_booking,name="cancel_booking"),
    path('booking/<int:id>/',booking_detail, name='booking_detail'),
    path('booking/<int:id>/<str:status>/',update_booking_status,name="update_booking_status"),
    path("provider/availability/", provider_availability, name="provider_availability"),   
    path("provider/availability/edit/<int:id>/",edit_availability, name="edit_availability"),
    path("provider/availability/delete/<int:id>/",delete_availability, name="delete_availability"),
    path("get-slots/<int:service_id>/",get_available_slots, name="get_slots"),
    path('upload-work/',upload_work_image, name='upload_work'),
    path('delete-work-image/<int:id>/',delete_work_image, name='delete_work_image'),
    path('edit-work-image/<int:id>/',edit_work_image, name='edit_work_image'),
]


