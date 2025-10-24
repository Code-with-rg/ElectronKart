from django.contrib import messages
import json
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.views import generic
from .models import Product, ProductImage, AccessoryDetail, MobileDetail, LaptopDetail, HeadphoneDetail
from .forms import ProductForm, ProductImageForm, MobileDetailForm, LaptopDetailForm, HeadphoneDetailForm, AccessoryDetailForm, ReviewForm
from django.contrib.auth.mixins import LoginRequiredMixin

class ChooseProductToList(LoginRequiredMixin, generic.TemplateView):
    template_name="Product/ProductCategorySelection.html"


class addSpecificationsView(generic.View):
    template_name = "Product/AddSpecification.html"

    def get(self, request, id, *args, **kwargs):
        product = get_object_or_404(Product, pk=id)
        return render(request, self.template_name, context={"product": product})

    def post(self, request, id, *args, **kwargs):
        specs_json = request.POST.get('specifications_json')
        product = get_object_or_404(Product, pk=id)

        try:
            specs = json.loads(specs_json)
            product.specifications = specs
            product.save()

            return redirect(reverse("product_detail", kwargs={'pk': id}))
        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)    


class AccessesoryAddView(LoginRequiredMixin, generic.View):
    template_name = "Product/ADDaccessory.html"

    def get(self, request, *args, **kwargs):
        if not request.user.sellers.exists():
            return redirect("seller_register")

        form = ProductForm()
        form2 = AccessoryDetailForm()
        form3 = ProductImageForm()

        return render(request, self.template_name, {
            'form': form,
            'form2': form2,
            'form3': form3
        })

    def post(self, request, *args, **kwargs):
        if not request.user.sellers.exists():
            return redirect("seller_register")

        form = ProductForm(request.POST, request.FILES)
        form2 = AccessoryDetailForm(request.POST)

        if form.is_valid() and form2.is_valid():
            product = form.save(commit=False)
            product.seller = request.user.sellers.first()
            product.save()

            accessory = form2.save(commit=False)
            accessory.product = product
            accessory.save()

            images = request.FILES.getlist('images')
            for image in images:
                ProductImage.objects.create(product=product, image=image)

            return redirect(reverse('AddSpecs', kwargs={'id': product.id}))

        return render(request, self.template_name, {
            'form': form,
            'form2': form2,
        })

class MobileAddView(LoginRequiredMixin, generic.View):
    template_name = "Product/ADDMobile.html"

    def get(self, request, *args, **kwargs):
        if not request.user.sellers.exists():
            return redirect("seller_register")

        form = ProductForm()
        form2 = MobileDetailForm()

        return render(request, self.template_name, {
            'form': form,
            'form2': form2,
        })

    def post(self, request, *args, **kwargs):
        if not request.user.sellers.exists():
            return redirect("seller_register")

        form = ProductForm(request.POST, request.FILES)
        form2 = MobileDetailForm(request.POST)

        if form.is_valid() and form2.is_valid():
            product = form.save(commit=False)
            product.seller = request.user.sellers.first()
            product.save()

            mobile = form2.save(commit=False)
            mobile.product = product
            mobile.save()

            images = request.FILES.getlist('images')
            for image in images:
                ProductImage.objects.create(product=product, image=image)

            return redirect(reverse('AddSpecs', kwargs={'id': product.id}))

        return render(request, self.template_name, {
            'form': form,
            'form2': form2,
        })

class LaptopAddView(LoginRequiredMixin, generic.View):
    template_name = "Product/ADDLaptop.html"

    def get(self, request, *args, **kwargs):
        if not request.user.sellers.exists():
            return redirect("seller_register")

        form = ProductForm()
        form2 = LaptopDetailForm()

        return render(request, self.template_name, {
            'form': form,
            'form2': form2,
        })

    def post(self, request, *args, **kwargs):
        if not request.user.sellers.exists():
            return redirect("seller_register")

        form = ProductForm(request.POST, request.FILES)
        form2 = LaptopDetailForm(request.POST)

        if form.is_valid() and form2.is_valid():
            product = form.save(commit=False)
            product.seller = request.user.sellers.first()
            product.save()

            laptop = form2.save(commit=False)
            laptop.product = product
            laptop.save()

            images = request.FILES.getlist('images')
            for image in images:
                ProductImage.objects.create(product=product, image=image)

            return redirect(reverse('AddSpecs', kwargs={'id': product.id}))

        return render(request, self.template_name, {
            'form': form,
            'form2': form2,
        })

class HeadphoneAddView(LoginRequiredMixin, generic.View):
    template_name = "Product/ADDHeadphone.html"

    def get(self, request, *args, **kwargs):
        if not request.user.sellers.exists():
            return redirect("seller_register")

        form = ProductForm()
        form2 = HeadphoneDetailForm()

        return render(request, self.template_name, {
            'form': form,
            'form2': form2,
        })

    def post(self, request, *args, **kwargs):
        if not request.user.sellers.exists():
            return redirect("seller_register")

        form = ProductForm(request.POST, request.FILES)
        form2 = HeadphoneDetailForm(request.POST)

        if form.is_valid() and form2.is_valid():
            product = form.save(commit=False)
            product.seller = request.user.sellers.first()
            product.save()

            headphone = form2.save(commit=False)
            headphone.product = product
            headphone.save()

            images = request.FILES.getlist('images')
            for image in images:
                ProductImage.objects.create(product=product, image=image)

            return redirect(reverse('AddSpecs', kwargs={'id': product.id}))

        return render(request, self.template_name, {
            'form': form,
            'form2': form2,
        })
    
class MyProductView(LoginRequiredMixin, generic.View):
    template_name = "Product/MyProducts.html"

    def get(self, request, *args, **kwargs):
        if not request.user.sellers.exists():
            return redirect("seller_register")

        seller = request.user.sellers.first()
        products = Product.objects.filter(seller=seller).prefetch_related('images').order_by('-created_at')

        return render(request, self.template_name, {
            'products': products
        })


class DeleteProductView(LoginRequiredMixin, generic.View):
    def get(self, request, pk):
        product = get_object_or_404(Product, pk=pk, seller=request.user.sellers.first())
        product.delete()
        messages.success(request, "Product deleted successfully.")
        return redirect('my_products')  # Use the correct name for your view

class ProductDetailView(generic.DetailView):
    model = Product
    template_name = "Product/ProductDetailView.html"
    context_object_name = "product"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = self.get_object()
        context["user"] = product.seller.user  # Fetching actual user from Seller relation
        context["reviews"] = product.reviews.all()  # Related name in Review model
        context['specs'] = product.specifications
        return context

####################################################################### Update Of Products


class AccessoryUpdateView(LoginRequiredMixin, generic.View):
    template_name = "Product/ADDaccessory.html"

    def get(self, request, pk, *args, **kwargs):
        product = get_object_or_404(Product, pk=pk, seller=request.user.sellers.first())
        accessory = get_object_or_404(AccessoryDetail, product=product)

        form = ProductForm(instance=product)
        form2 = AccessoryDetailForm(instance=accessory)

        return render(request, self.template_name, {
            'form': form,
            'form2': form2,
            'product': product
        })

    def post(self, request, pk, *args, **kwargs):
        product = get_object_or_404(Product, pk=pk, seller=request.user.sellers.first())
        accessory = get_object_or_404(AccessoryDetail, product=product)

        form = ProductForm(request.POST, request.FILES, instance=product)
        form2 = AccessoryDetailForm(request.POST, instance=accessory)

        if form.is_valid() and form2.is_valid():
            product = form.save()
            accessory = form2.save(commit=False)
            accessory.product = product
            accessory.save()

            images = request.FILES.getlist('images')
            for image in images:
                ProductImage.objects.create(product=product, image=image)

            messages.success(request, "Accessory updated successfully.")
            return redirect(reverse('product_detail', kwargs={'pk': product.pk}))

        return render(request, self.template_name, {
            'form': form,
            'form2': form2,
            'product': product
        })
class MobileUpdateView(LoginRequiredMixin, generic.View):
    template_name = "Product/ADDMobile.html"

    def get(self, request, pk, *args, **kwargs):
        product = get_object_or_404(Product, pk=pk, seller=request.user.sellers.first())
        mobile = get_object_or_404(MobileDetail, product=product)

        form = ProductForm(instance=product)
        form2 = MobileDetailForm(instance=mobile)

        return render(request, self.template_name, {'form': form, 'form2': form2, 'product': product})

    def post(self, request, pk, *args, **kwargs):
        product = get_object_or_404(Product, pk=pk, seller=request.user.sellers.first())
        mobile = get_object_or_404(MobileDetail, product=product)

        form = ProductForm(request.POST, request.FILES, instance=product)
        form2 = MobileDetailForm(request.POST, instance=mobile)

        if form.is_valid() and form2.is_valid():
            product = form.save()
            mobile = form2.save(commit=False)
            mobile.product = product
            mobile.save()

            images = request.FILES.getlist('images')
            for image in images:
                ProductImage.objects.create(product=product, image=image)

            messages.success(request, "Mobile updated successfully.")
            return redirect(reverse('product_detail', kwargs={'pk': product.pk}))

        return render(request, self.template_name, {'form': form, 'form2': form2, 'product': product})

class LaptopUpdateView(LoginRequiredMixin, generic.View):
    template_name = "Product/ADDLaptop.html"

    def get(self, request, pk, *args, **kwargs):
        product = get_object_or_404(Product, pk=pk, seller=request.user.sellers.first())
        laptop = get_object_or_404(LaptopDetail, product=product)

        form = ProductForm(instance=product)
        form2 = LaptopDetailForm(instance=laptop)

        return render(request, self.template_name, {'form': form, 'form2': form2, 'product': product})

    def post(self, request, pk, *args, **kwargs):
        product = get_object_or_404(Product, pk=pk, seller=request.user.sellers.first())
        laptop = get_object_or_404(LaptopDetail, product=product)

        form = ProductForm(request.POST, request.FILES, instance=product)
        form2 = LaptopDetailForm(request.POST, instance=laptop)

        if form.is_valid() and form2.is_valid():
            product = form.save()
            laptop = form2.save(commit=False)
            laptop.product = product
            laptop.save()

            images = request.FILES.getlist('images')
            for image in images:
                ProductImage.objects.create(product=product, image=image)

            messages.success(request, "Laptop updated successfully.")
            return redirect(reverse('product_detail', kwargs={'pk': product.pk}))

        return render(request, self.template_name, {'form': form, 'form2': form2, 'product': product})
    
class HeadphoneUpdateView(LoginRequiredMixin, generic.View):
    template_name = "Product/ADDHeadphone.html"

    def get(self, request, pk, *args, **kwargs):
        product = get_object_or_404(Product, pk=pk, seller=request.user.sellers.first())
        headphone = get_object_or_404(HeadphoneDetail, product=product)

        form = ProductForm(instance=product)
        form2 = HeadphoneDetailForm(instance=headphone)

        return render(request, self.template_name, {'form': form, 'form2': form2, 'product': product})

    def post(self, request, pk, *args, **kwargs):
        product = get_object_or_404(Product, pk=pk, seller=request.user.sellers.first())
        headphone = get_object_or_404(HeadphoneDetail, product=product)

        form = ProductForm(request.POST, request.FILES, instance=product)
        form2 = HeadphoneDetailForm(request.POST, instance=headphone)

        if form.is_valid() and form2.is_valid():
            product = form.save()
            headphone = form2.save(commit=False)
            headphone.product = product
            headphone.save()

            images = request.FILES.getlist('images')
            for image in images:
                ProductImage.objects.create(product=product, image=image)

            messages.success(request, "Headphone updated successfully.")
            return redirect(reverse('product_detail', kwargs={'pk': product.pk}))

        return render(request, self.template_name, {'form': form, 'form2': form2, 'product': product})

