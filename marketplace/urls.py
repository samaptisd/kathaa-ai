from django.urls import path

from . import views

urlpatterns = [
    path("", views.MarketplaceView.as_view(), name="market"),
    path("webhook/", views.razorpay_webhook, name="market-webhook"),
    path("<int:course_id>/", views.CourseDetailView.as_view(), name="market-course"),
    path("purchase/<int:purchase_id>/success/", views.PurchaseSuccessView.as_view(), name="purchase-success"),
]
