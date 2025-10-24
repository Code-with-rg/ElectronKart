# forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Customer, Seller

class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs.update({
                'class': 'w-full px-4 py-2 rounded-lg border border-gray-300 dark:border-gray-700 '
                         'bg-gray-50 dark:bg-gray-900 focus:ring-2 focus:ring-brand focus:border-brand '
                         'outline-none transition'
            })

from django import forms
from django.contrib.auth.forms import AuthenticationForm

class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-gray-50 dark:bg-gray-900 focus:ring-2 focus:ring-brand focus:border-brand outline-none transition'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-gray-50 dark:bg-gray-900 focus:ring-2 focus:ring-brand focus:border-brand outline-none transition'
        })
    )

class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ["Address", "City", "State", "ZipCode", "MobileNumber", "ProfileImage"]
    def __init__(self, *args, **kwargs):
        super(CustomerForm, self).__init__(*args, **kwargs)
        for field_name in self.fields:
            self.fields[field_name].widget.attrs['class'] = 'form-control'       

class SellerForm(forms.ModelForm):
    class Meta:
        model = Seller
        fields = ["Address", "City", "State", "ZipCode", "MobileNumber", "StoreName", "business_type","gst_number", "pan_number", "bank_account_number", "ifsc_code", "bank_name", "ProfileImage", "StoreLogo"]
    def __init__(self, *args, **kwargs):
        super(SellerForm, self).__init__(*args, **kwargs)
        for field_name in self.fields:
            self.fields[field_name].widget.attrs['class'] = 'form-control'       


from django import forms
from .models import Seller

class SellerUpdateForm(forms.ModelForm):
    class Meta:
        model = Seller
        fields = [
            'MobileNumber', 'StoreName', 'Address', 'City', 'State', 'ZipCode',
            'business_type', 'gst_number', 'pan_number', 'bank_account_number',
            'ifsc_code', 'bank_name', 'ProfileImage', 'StoreLogo',
        ]
