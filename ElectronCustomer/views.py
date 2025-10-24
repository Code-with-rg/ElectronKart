from django.shortcuts import render, redirect, get_object_or_404
from django.views import View, generic
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.core.exceptions import PermissionDenied
from django.db.models import Sum, Count
from django.utils import timezone
from django.utils.timezone import now
from datetime import timedelta
from calendar import month_name

from Products.models import Product, Review
from Products.forms import ReviewForm
from UserAccount.models import Customer, Seller
from .models import Cart, Order, OrderItem


# ======================= CUSTOMER PRODUCT LIST & DETAIL =======================

class CustomerProductView(generic.ListView):
    model = Product
    template_name = "ElectronCustomer/Dashboard.html"
    context_object_name = "products"
    ordering = ['-created_at']

    def get_queryset(self):
        return Product.objects.all().prefetch_related('images')[::-1]


class CustomerProductDetailsView(LoginRequiredMixin, generic.DetailView):
    model = Product
    template_name = "ElectronCustomer/customerDetail.html"
    context_object_name = "product"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = self.get_object()
        context["user"] = product.seller.user
        context["reviews"] = product.reviews.all().order_by('-created_at')
        context["specs"] = product.specifications
        context["review_form"] = ReviewForm()
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = ReviewForm(request.POST)
        if form.is_valid():
            if Review.objects.filter(product=self.object, user=request.user).exists():
                form.add_error(None, "You have already reviewed this product.")
            else:
                review = form.save(commit=False)
                review.product = self.object
                review.user = request.user
                review.save()
                return redirect('product_detail', slug=self.object.slug)
        context = self.get_context_data()
        context["review_form"] = form
        return self.render_to_response(context)


class SubmitReviewView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        product = get_object_or_404(Product, slug=kwargs.get('slug'))
        if Review.objects.filter(product=product, user=request.user).exists():
            return JsonResponse({'success': False, 'error': 'You have already reviewed this product.'}, status=400)

        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()
            return JsonResponse({
                'success': True,
                'username': request.user.username,
                'rating': review.rating,
                'comment': review.comment,
                'created_at': review.created_at.strftime("%d %b %Y")
            })
        return JsonResponse({'success': False, 'errors': form.errors}, status=400)


# ======================= CART VIEWS =======================

class CartView(LoginRequiredMixin, View):
    def get(self, request, pk, *args, **kwargs):
        customer = get_object_or_404(Customer, user=request.user)
        product = get_object_or_404(Product, pk=pk)
        cart_item, created = Cart.objects.get_or_create(customer=customer, product=product)

        if not created:
            cart_item.quantity += 1
            cart_item.save()

        return redirect('Cart')


class SeeCartView(LoginRequiredMixin, View):
    template_name = "ElectronCustomer/CustomerCart.html"

    def get(self, request, *args, **kwargs):
        customer = get_object_or_404(Customer, user=request.user)
        cart_items = Cart.objects.filter(customer=customer)
        total = sum(item.total_price for item in cart_items)
        return render(request, self.template_name, {'cart_items': cart_items, 'total': total})


class RemoveCartItemView(LoginRequiredMixin, View):
    def post(self, request, pk, *args, **kwargs):
        customer = get_object_or_404(Customer, user=request.user)
        cart_item = get_object_or_404(Cart, pk=pk, customer=customer)
        cart_item.delete()
        return redirect('Cart')


class UpdateCartItemView(LoginRequiredMixin, View):
    def post(self, request, pk, *args, **kwargs):
        customer = get_object_or_404(Customer, user=request.user)
        cart_item = get_object_or_404(Cart, pk=pk, customer=customer)

        quantity = int(request.POST.get('quantity', 1))
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
        else:
            cart_item.delete()

        return redirect('Cart')


# ======================= CHECKOUT & ORDER =======================

class CheckoutView(LoginRequiredMixin, View):
    template_name = "ElectronCustomer/Checkout.html"

    def get(self, request, *args, **kwargs):
        customer = get_object_or_404(Customer, user=request.user)
        cart_items = Cart.objects.filter(customer=customer)
        total = sum(item.total_price for item in cart_items)
        return render(request, self.template_name, {'cart_items': cart_items, 'total': total})

    def post(self, request, *args, **kwargs):
        customer = get_object_or_404(Customer, user=request.user)
        cart_items = Cart.objects.filter(customer=customer)

        if not cart_items.exists():
            return redirect('checkout')

        shipping_address = request.POST.get('address')
        if not shipping_address:
            return redirect('checkout')

        total_amount = sum(item.total_price for item in cart_items)

        order = Order.objects.create(
            customer=customer,
            shipping_address=shipping_address,
            total_amount=total_amount,
            status='pending',
            order_date=timezone.now()
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price_at_purchase=item.product.price
            )

        cart_items.delete()
        return redirect('order_success')


class OrderSuccessView(View):
    def get(self, request):
        return render(request, "ElectronCustomer/OrderSuccess.html")


# ======================= CUSTOMER DASHBOARD =======================

import json
from decimal import Decimal

class CustomerDashboardView(LoginRequiredMixin, View):
    template_name = "ElectronCustomer/AnalysisPage.html"

    def get(self, request, *args, **kwargs):
        user = request.user
        customer = get_object_or_404(Customer, user=user)

        total_spent = (
            Order.objects.filter(customer=customer)
            .aggregate(total=Sum('total_amount'))
            .get('total') or 0
        )

        total_orders = Order.objects.filter(customer=customer).count()
        total_products = (
            Product.objects.filter(orderitem__order__customer=customer)
            .distinct()
            .count()
        )

        six_months_ago = now() - timedelta(days=180)
        orders_last_6_months = (
            Order.objects.filter(customer=customer, order_date__gte=six_months_ago)
            .values('order_date__year', 'order_date__month')
            .annotate(month_spent=Sum('total_amount'))
            .order_by('order_date__year', 'order_date__month')
        )

        today = now().date()
        spending_labels, spending_data = [], []
        for i in range(5, -1, -1):
            dt = today.replace(day=1) - timedelta(days=30 * i)
            label = f"{month_name[dt.month]} {dt.year}"
            spending_labels.append(label)
            matching = next(
                (o for o in orders_last_6_months if o['order_date__year'] == dt.year and o['order_date__month'] == dt.month),
                None
            )
            # ✅ Convert Decimal to float
            value = float(matching['month_spent']) if matching else 0
            spending_data.append(value)

        orders_status_counts = (
            Order.objects.filter(customer=customer)
            .values('status')
            .annotate(count=Count('id'))
        )

        status_map = {
            'pending': 'Pending',
            'processing': 'Processing',
            'shipped': 'Shipped',
            'delivered': 'Delivered',
            'cancelled': 'Cancelled',
        }

        order_status_labels, order_status_data = [], []
        for status, label in status_map.items():
            order_status_labels.append(label)
            count = next((o['count'] for o in orders_status_counts if o['status'] == status), 0)
            order_status_data.append(count)

        context = {
            'total_spent': total_spent,  # still Decimal, but displayed fine in template
            'total_orders': total_orders,
            'total_products': total_products,
            'spending_labels': json.dumps(spending_labels),
            'spending_data': json.dumps(spending_data),
            'order_status_labels': json.dumps(order_status_labels),
            'order_status_data': json.dumps(order_status_data),
        }
        return render(request, self.template_name, context)


# ElectronCustomer/views.py
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Cart, Order, OrderItem
from Products.models import Product
from UserAccount.models import Customer

class BuyNowView(LoginRequiredMixin, View):
    def get(self, request, pk, *args, **kwargs):
        # Get the logged-in customer
        customer = get_object_or_404(Customer, user=request.user)

        # Get the product (this was missing earlier)
        product = get_object_or_404(Product, pk=pk)

        # Add to cart (or update if already exists)
        cart_item, created = Cart.objects.get_or_create(
            customer=customer,
            product=product,   # 🔥 This fixes the NULL error
            defaults={'quantity': 1}
        )
        if not created:
            cart_item.quantity += 1
            cart_item.save()

        return redirect("checkout")  # change to your cart page URL name



# ======================= ORDER HISTORY & DETAILS =======================

class OrderHistoryView(LoginRequiredMixin, View):
    template_name = "ElectronCustomer/OrderHistory.html"

    def get(self, request, *args, **kwargs):
        customer = get_object_or_404(Customer, user=request.user)
        orders = Order.objects.filter(customer=customer).order_by('-order_date')
        return render(request, self.template_name, {'orders': orders})


class OrderDetailView(LoginRequiredMixin, View):
    template_name = "ElectronCustomer/OrderDetail.html"

    def get(self, request, pk, *args, **kwargs):
        customer = get_object_or_404(Customer, user=request.user)
        order = get_object_or_404(Order, pk=pk, customer=customer)
        items = order.items.all()
        return render(request, self.template_name, {'order': order, 'items': items})

from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required
def update_order_status(request, pk):
    seller = get_object_or_404(Seller, user=request.user)
    order = get_object_or_404(Order, id=pk)
    seller_items = order.items.filter(product__seller=seller)

    if not seller_items.exists():
        messages.error(request, "You don't have permission to update this order.")
        return redirect('seller_orders')

    new_status = request.POST.get('status')
    if new_status in dict(Order.STATUS_CHOICES):
        order.status = new_status
        order.save()
        messages.success(request, f"Order status updated to {new_status}.")
    else:
        messages.error(request, "Invalid status selected.")

    # Use pk here to match the URL pattern
    return redirect('seller_order_detail', pk=order.id)
