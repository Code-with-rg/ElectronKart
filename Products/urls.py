from django.urls import path
from .views import ChooseProductToList, AccessesoryAddView, addSpecificationsView, MobileAddView, LaptopAddView, HeadphoneAddView, MyProductView, DeleteProductView, ProductDetailView, AccessoryUpdateView, MobileUpdateView, LaptopUpdateView, HeadphoneUpdateView
urlpatterns = [
    path("choose-category/", ChooseProductToList.as_view(), name="ChooseCategory"),
    path("add-accessory/", AccessesoryAddView.as_view(), name="AddAccessory"),
    path("add-mobile/", MobileAddView.as_view(), name="AddMobile"),
    path("add-laptop/", LaptopAddView.as_view(), name="LaptopAdd"),
    path("add-headphone/", HeadphoneAddView.as_view(), name="HeadphoneAdd"),
    path("add-specs/<int:id>/", addSpecificationsView.as_view(), name="AddSpecs"),
    path("my-products/", MyProductView.as_view(), name="my_products"),
    path("delete-product/<int:pk>/", DeleteProductView.as_view(), name="delete_product"),
    path('product/<int:pk>/', ProductDetailView.as_view(), name='product_detail'),
    path('product/accessory/<int:pk>/edit/', AccessoryUpdateView.as_view(), name='accessory_update'),
    path('product/mobile/<int:pk>/edit/', MobileUpdateView.as_view(), name='mobile_update'),
    path('product/laptop/<int:pk>/edit/', LaptopUpdateView.as_view(), name='laptop_update'),
    path('product/headphone/<int:pk>/edit/', HeadphoneUpdateView.as_view(), name='headphone_update'),

]
