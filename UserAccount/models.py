from django.db import models
from django.contrib.auth.models import User
import uuid

class Customer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="customers")
    Address = models.CharField(max_length=1000)
    City = models.CharField(max_length=500)
    State = models.CharField(max_length=500)
    ZipCode = models.CharField(max_length=10)
    MobileNumber = models.CharField(max_length=15)
    ProfileImage = models.ImageField(upload_to='CustomerProfiles/')

class Seller(models.Model):
    BUSINESS_CHOICES = [
        ("individual", "Individual"),
        ("sole", "Sole Proprietorship"),
        ("partnership", "Partnership"),
        ("company", "Company"),
    ]
    user = models.ForeignKey(User,  on_delete=models.CASCADE, related_name="sellers")
    Address = models.CharField(max_length=1000)
    City = models.CharField(max_length=500)
    State = models.CharField(max_length=500)
    ZipCode = models.CharField(max_length=10)
    MobileNumber = models.CharField(max_length=15)
    StoreName = models.CharField(max_length=500)
    ProfileImage = models.ImageField(upload_to='SellerProfiles/', blank=True, null=True)
    StoreLogo = models.ImageField(upload_to="storeLogo/", blank=True, null=True)
    business_type = models.CharField(max_length=20, choices=BUSINESS_CHOICES, default="individual")
    gst_number = models.CharField(max_length=15, blank=True, null=True)
    pan_number = models.CharField(max_length=10, blank=True, null=True)
    bank_account_number = models.CharField(max_length=50)
    ifsc_code = models.CharField(max_length=20, blank=True, null=True)
    bank_name = models.CharField(max_length=100, blank=True, null=True)

    