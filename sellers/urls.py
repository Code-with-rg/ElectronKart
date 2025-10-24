from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.SellerDashboardView.as_view(), name='seller_dashboard'),
    path('dashboard-data/', views.SellerDashboardDataView.as_view(), name='seller_dashboard_data'), 
    path('orders/', views.SellerOrdersListView.as_view(), name='seller_orders'),
    path('order/<int:pk>/', views.SellerOrderDetailView.as_view(), name='seller_order_detail'),
]