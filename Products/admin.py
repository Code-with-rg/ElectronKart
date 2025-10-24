from django.contrib import admin
from .models import Category, Brand, Product, ProductImage, MobileDetail, LaptopDetail, HeadphoneDetail, Review, AccessoryDetail

admin.site.register(Category)
admin.site.register(Brand)
admin.site.register(Product)
admin.site.register(ProductImage)
admin.site.register(MobileDetail)
admin.site.register(LaptopDetail)
admin.site.register(HeadphoneDetail)
admin.site.register(Review)
admin.site.register(AccessoryDetail)