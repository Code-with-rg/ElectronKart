from django.contrib.auth.models import User
from django.db import models
from django.utils.text import slugify
from django.db.models.signals import pre_save
from django.dispatch import receiver
from ckeditor_uploader.fields import RichTextUploadingField
from UserAccount.models import Seller

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True, null=True)

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            num = 1
            while Product.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{num}"
                num += 1
            self.slug = slug
        super().save(*args, **kwargs)


class Brand(models.Model):
    name = models.CharField(max_length=100)
    logo = models.ImageField(upload_to='brands/')

    def __str__(self):
        return self.name
    

class Product(models.Model):
    seller = models.ForeignKey(Seller, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True, null=True)
    short_description = models.TextField(blank=True)
    long_description = RichTextUploadingField(
        help_text="Detailed product description with images and formatting",
        blank=True,
        null=True
    )
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField()
    is_available = models.BooleanField(default=True)
    specifications = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            num = 1
            while Product.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{num}"
                num += 1
            self.slug = slug
        super().save(*args, **kwargs)


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/')
    alt_text = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Image for {self.product.name}"

class MobileDetail(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE)
    ram = models.CharField(max_length=50)
    storage = models.CharField(max_length=50)
    battery = models.CharField(max_length=50)
    display_size = models.CharField(max_length=50)
    os = models.CharField(max_length=50)
    camera = models.CharField(max_length=100)

    def __str__(self):
        return f"Details for {self.product.name}"

class LaptopDetail(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE)
    processor = models.CharField(max_length=100)
    ram = models.CharField(max_length=50)
    storage = models.CharField(max_length=100)
    display_size = models.CharField(max_length=50)
    graphics_card = models.CharField(max_length=100, blank=True, null=True)
    os = models.CharField(max_length=50)

    def __str__(self):
        return f"Details for {self.product.name}"

class HeadphoneDetail(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE)
    type = models.CharField(max_length=50, choices=[('wired', 'Wired'), ('wireless', 'Wireless')])
    battery_life = models.CharField(max_length=50, blank=True, null=True)
    noise_cancellation = models.BooleanField(default=False)
    microphone = models.BooleanField(default=False)

    def __str__(self):
        return f"Details for {self.product.name}"


class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField()
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review by {self.user.username} on {self.product.name}"

class AccessoryDetail(models.Model):
    ACCESSORY_TYPE_CHOICES = [
        ('keyboard', 'Keyboard'),
        ('mouse', 'Mouse'),
        ('webcam', 'Webcam'),
        ('ssd', 'SSD'),
        ('hdd', 'HDD'),
        ('monitor', 'Monitor'),
        ('others', 'Others'),
    ]

    product = models.OneToOneField(Product, on_delete=models.CASCADE)
    accessory_type = models.CharField(max_length=255, choices=ACCESSORY_TYPE_CHOICES)
    compatibility = models.CharField(max_length=255, blank=True, help_text="e.g. Windows, Mac, Linux")
    connectivity = models.CharField(max_length=100, blank=True, help_text="e.g. USB, Bluetooth, Wi-Fi")
    color = models.CharField(max_length=255, blank=True)
    size = models.CharField(max_length=255, blank=True)
    warranty = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"{self.accessory_type.title()} Details for {self.product.name}"

