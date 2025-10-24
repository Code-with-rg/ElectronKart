from django.shortcuts import render, redirect
from django.views import generic
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.urls import reverse_lazy
import json, re
from django.contrib.auth import login, authenticate
from .models import Customer, Seller
from .forms import RegisterForm, CustomerForm, SellerForm, LoginForm, SellerUpdateForm
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.mixins import LoginRequiredMixin


class RegisterView(generic.View):
    model = User
    template_name = 'Authentication/register.html'

    def get(self, request, *args, **kwargs):
        form = RegisterForm()
        return render(request, self.template_name, context={"form": form})
    
    def post(self, request, *args, **kwargs):
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("Login")
        return render(request, self.template_name, context={"form": form})


class LoginView(generic.View):
    template_name = 'Authentication/login.html'

    def get(self, request, *args, **kwargs):
        form = LoginForm(request=request)   # request pass karna zaroori hai
        return render(request, self.template_name, context={"form": form})

    def post(self, request, *args, **kwargs):
        form = LoginForm(request=request, data=request.POST)  # request + data
        if form.is_valid():
            user = form.get_user()
            login(request, user)

            # handle next first
            next_url = request.GET.get("next") or request.POST.get("next")
            if next_url:
                return redirect(next_url)

            if user.customers.exists():
                return redirect("Customer_Profile")
            elif user.sellers.exists():
                return redirect("Seller_Profile")
            elif not user.sellers.exists() and not user.customers.exists():
                return redirect("RoleSelection")

            return redirect("home")

        return render(request, self.template_name, {
            "form": form,
            "message": "Incorrect Username or Password"
        })



class LogoutView(generic.View):
    success_url=reverse_lazy('Login') 
    def get(self, request, *args, **kwargs):
        logout(request)
        return redirect(self.success_url)

    def post(self, request, *args, **kwargs):
        logout(request)
        return redirect(self.success_url)  

class BeCustomer(generic.View):
    model = Customer
    template_name = 'Authentication/beCustomer.html'

    def get(self, request, *args, **kwargs):
        user = request.user
        if user.customers.exists():
                return redirect("Customer_Profile")
        form = CustomerForm()
        return render(request, self.template_name, context={"form": form})
    
    def post(self, request, *args, **kwargs):
        form = CustomerForm(request.POST, request.FILES)
        if form.is_valid():
            user = request.user
            Address = form.cleaned_data['Address']
            City = form.cleaned_data['City']
            State = form.cleaned_data['State']
            ZipCode = form.cleaned_data['ZipCode']
            MobileNumber = form.cleaned_data['MobileNumber']
            ProfileImage = form.cleaned_data['ProfileImage']
            if user.customers.exists():
                return redirect("Customer_Profile")

            customer = Customer(
            user=user,
            Address=Address,
            City=City,
            State=State,
            ZipCode=ZipCode,
            MobileNumber=MobileNumber,
            ProfileImage=ProfileImage
        )
            customer.save()
            return redirect("Customer_Profile")
    
        print("Form errors:", form.errors)
        return render(request, self.template_name, context={"form": form})


class BeSeller(generic.View):
    model = Seller
    template_name = 'Authentication/beSeller.html'

    def get(self, request, *args, **kwargs):

        if request.user.sellers.exists():
            return redirect("Seller_Profile")

        form = SellerForm()
        return render(request, self.template_name, context={"form": form})
    
    def post(self, request, *args, **kwargs):
        if request.user.sellers.exists():
            return redirect("Seller_Profile")
        if request.method == 'POST':
            form = SellerForm(request.POST,request.FILES)
            if form.is_valid() :
                user = request.user
                Address = form.cleaned_data['Address']
                City = form.cleaned_data['City']
                State = form.cleaned_data['State']
                ZipCode = form.cleaned_data['ZipCode']
                MobileNumber = form.cleaned_data['MobileNumber']
                StoreName = form.cleaned_data['StoreName']
                business_type = form.cleaned_data['business_type']
                gst_number = form.cleaned_data['gst_number']
                pan_number = form.cleaned_data['pan_number']
                bank_account_number = form.cleaned_data['bank_account_number']
                ifsc_code = form.cleaned_data['ifsc_code']
                bank_name = form.cleaned_data['bank_name']
                ProfileImage = form.cleaned_data['ProfileImage']
                StoreLogo = form.cleaned_data['StoreLogo']
                seller = Seller(user=user,Address=Address, City=City, State=State, ZipCode=ZipCode, MobileNumber=MobileNumber, StoreName=StoreName, ProfileImage=ProfileImage, StoreLogo=StoreLogo, business_type=business_type,gst_number=gst_number, pan_number=pan_number, bank_account_number=bank_account_number, ifsc_code=ifsc_code, bank_name=bank_name )
                seller.save()  
                return redirect("Seller_Profile")
        else :
            return render(request, self.template_name, context={"form":form})

class RoleSelect(generic.TemplateView):
    template_name = "Authentication/RoleSelector.html"

class CustomerProfileView(LoginRequiredMixin,generic.View):
    template_name = "Authentication/CustomerProfile.html"
    def get(self, request, *args, **kwargs):
        user = request.user
        print(user)

        try:
            customer = Customer.objects.filter(user=user).first()
        except Customer.DoesNotExist:
            return redirect("customer_register")  
        context = {"Customer": customer}
        return render(request, self.template_name, context)
    

class SellerProfileView(LoginRequiredMixin, generic.View):
    template_name = "Authentication/SellerProfile.html"

    def get(self, request, *args, **kwargs):
        user = request.user
        print(user)

        try:
            seller = Seller.objects.get(user=user)
        except Seller.DoesNotExist:
            return redirect("seller_register")  

        context = {"seller": seller}
        return render(request, self.template_name, context)

from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect
from .models import Customer
from django.contrib import messages

class CustomerProfileUpdateView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        user = request.user
        try:
            customer = Customer.objects.get(user=user)
        except Customer.DoesNotExist:
            messages.error(request, "Customer profile not found.")
            return redirect("Customer_Profile")
        
        # Update User fields
        first_name = request.POST.get('first_name', user.first_name)
        last_name = request.POST.get('last_name', user.last_name)
        user.first_name = first_name
        user.last_name = last_name
        user.save()

        # Update Customer fields
        customer.MobileNumber = request.POST.get('MobileNumber', customer.MobileNumber)
        customer.Address = request.POST.get('Address', customer.Address)
        customer.City = request.POST.get('City', customer.City)
        customer.State = request.POST.get('State', customer.State)
        customer.ZipCode = request.POST.get('ZipCode', customer.ZipCode)

        # Update profile image if uploaded
        if 'ProfileImage' in request.FILES:
            customer.ProfileImage = request.FILES['ProfileImage']

        customer.save()

        messages.success(request, "Profile updated successfully.")
        return redirect("Customer_Profile")


from .models import Seller

class SellerProfileUpdateView(LoginRequiredMixin, View):
    template_name = "Authentication/SellerProfile.html"

    def get(self, request):
        seller = Seller.objects.get(user=request.user)
        return render(request, self.template_name, {
            'seller': seller,
            'business_choices': Seller.BUSINESS_CHOICES,  # pass choices here
        })

    def post(self, request):
        seller = Seller.objects.get(user=request.user)
        form = SellerUpdateForm(request.POST, request.FILES, instance=seller)
        if form.is_valid():
            form.save()
            return redirect('Seller_Profile')
        else:
            return render(request, self.template_name, {
                'seller': seller,
                'form': form,
                'business_choices': Seller.BUSINESS_CHOICES,  # pass choices here too
            })


