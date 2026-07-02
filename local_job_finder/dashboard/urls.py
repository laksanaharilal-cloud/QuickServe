from django.urls import path
from . import views

app_name="dashboard"

urlpatterns = [
    path('', views.dashboard_home, name='dashboard_home'),
    path("providers/", views.provider_list, name="provider_list"),
    path("providers/approve/<int:id>/", views.approve_provider, name="approve_provider"),
    path("providers/reject/<int:id>/", views.reject_provider, name="reject_provider"),
    path("provider/view/<int:id>/",views.provider_detail, name="provider_detail"),
    path("users/", views.user_list, name="user_list"),
    path("users/<int:id>/",views.user_detail,name="user_detail"),
    path("users/block/<int:id>/", views.block_user, name="block_user"),
    path("users/unblock/<int:id>/", views.unblock_user, name="unblock_user"),
    path("categories/", views.category_list, name="category_list"),
    path("categories/add/", views.add_category, name="add_category"),
    path("categories/edit/<int:id>/", views.edit_category, name="edit_category"),
    path("categories/delete/<int:id>/", views.delete_category, name="delete_category"),
    path("bookings/", views.admin_bookings, name="admin_bookings"),
    path("bookings/cancel/<int:id>/", views.admin_cancel_booking, name="admin_cancel_booking"),
    path('complaints/', views.complaint_list, name='complaint_list'),
    path('complaints/<int:id>/', views.complaint_detail, name='complaint_detail'),
    path("reviews/", views.admin_reviews, name="admin_reviews"),
    path("pricing/", views.pricing_list, name="pricing_list"),
    path("pricing/add/", views.add_pricing, name="add_pricing"),
    path("pricing/edit/<int:id>/", views.edit_pricing, name="edit_pricing"),
    path("pricing/delete/<int:id>/", views.delete_pricing, name="delete_pricing"),
    ]