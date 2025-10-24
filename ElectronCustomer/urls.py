from django.urls import path
from .views import (
    CustomerProductView,
    CustomerProductDetailsView,
    SubmitReviewView,
    CartView,
    SeeCartView,
    UpdateCartItemView,
    RemoveCartItemView,
    CheckoutView,OrderSuccessView, CustomerDashboardView, BuyNowView, OrderHistoryView, OrderDetailView, update_order_status
)

urlpatterns = [
    path("", CustomerProductView.as_view(), name='customer_dashboard'),
    path("product/<int:pk>/", CustomerProductDetailsView.as_view(), name='customer_Detail_view'),
    path("product/<slug:slug>/submit-review/", SubmitReviewView.as_view(), name='submit_review'),
    
    path("cart/<int:pk>/", CartView.as_view(), name="CustomerCart"),  # Add-to-cart
    path("cart/", SeeCartView.as_view(), name="Cart"),                # View cart
    
    path("update-cart/<int:pk>/", UpdateCartItemView.as_view(), name="update-cart"),
    path("remove-cart/<int:pk>/", RemoveCartItemView.as_view(), name="remove-cart"),
    path("checkout/", CheckoutView.as_view(), name="checkout"),
    path("order-success/", OrderSuccessView.as_view(), name="order_success"),
    path('buy-now/<int:pk>/', BuyNowView.as_view(), name='buy_now'),
    path('customer/dashboard/', CustomerDashboardView.as_view(), name='customer_dashboard_x'),
    path('orders/', OrderHistoryView.as_view(), name='order_history'),
    path('orders/<int:pk>/', OrderDetailView.as_view(), name='order_detail'),
    path('orders/update-status/<int:pk>/', update_order_status, name='update_order_status'),
]
