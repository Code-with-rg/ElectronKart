from django.urls import path
from .views import RegisterView, LoginView, LogoutView, RoleSelect, BeCustomer, BeSeller, CustomerProfileView, SellerProfileView,  CustomerProfileUpdateView, SellerProfileUpdateView

urlpatterns = [
    path('register/', RegisterView.as_view(), name="Register"),
    path("login/", LoginView.as_view(), name="Login"),
    path('logout/', LogoutView.as_view(), name="Logout"),
    path('role-selection/', RoleSelect.as_view(), name="RoleSelection"),
    path('be-customer/', BeCustomer.as_view(), name="customer_register"),
    path('be-seller/', BeSeller.as_view(), name="seller_register"),
    path('customer/profile/', CustomerProfileView.as_view(), name="Customer_Profile"),
    path('seller/profile/', SellerProfileView.as_view(), name='Seller_Profile'),
    path('seller/profile/update/', SellerProfileUpdateView.as_view(), name='seller_profile_update'),
    path('customer/profile/update/', CustomerProfileUpdateView.as_view(), name='customer_profile_update'),
]

