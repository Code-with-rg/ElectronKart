from django.shortcuts import render
from django.views import View
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum, Count
from django.utils.timezone import now
from django.http import JsonResponse
from datetime import timedelta, datetime
from ElectronCustomer.models import Order
from Products.models import Product
from UserAccount.models import Seller
from django.core.exceptions import PermissionDenied


class SellerDashboardView(LoginRequiredMixin, View):
    template_name = "Product/seller_dashboard.html"

    def get(self, request, *args, **kwargs):
        seller = get_object_or_404(Seller, user=request.user)

        # Total income from all orders' seller items
        total_income = (
            Order.objects.filter(items__product__seller=seller)
            .aggregate(
                income=Sum('items__price_at_purchase')
            )['income'] or 0
        )

        # Total products count for this seller
        total_products = Product.objects.filter(seller=seller).count()

        # Total orders that contain seller's products
        total_orders = Order.objects.filter(items__product__seller=seller).distinct().count()

        # Income over last 6 months - grouped by month
        six_months_ago = now() - timedelta(days=180)
        orders_last_6_months = (
            Order.objects.filter(order_date__gte=six_months_ago, items__product__seller=seller)
            .values('order_date__year', 'order_date__month')
            .annotate(month_income=Sum('items__price_at_purchase'))
            .order_by('order_date__year', 'order_date__month')
        )

        # Prepare labels and data for income chart
        income_labels = []
        income_data = []
        from calendar import month_name

        today = now().date()
        for i in range(5, -1, -1):  # 5 months ago to current month
            dt = today.replace(day=1) - timedelta(days=30 * i)
            label = f"{month_name[dt.month]} {dt.year}"
            income_labels.append(label)
            # find matching data
            matching = next(
                (o for o in orders_last_6_months if o['order_date__year'] == dt.year and o['order_date__month'] == dt.month),
                None
            )
            income_data.append(float(matching['month_income']) if matching and matching['month_income'] else 0)

        # Orders status breakdown (for seller's orders)
        orders_status_counts = (
            Order.objects.filter(items__product__seller=seller)
            .values('status')
            .annotate(count=Count('id'))
        )

        # Map statuses and counts
        order_status_labels = []
        order_status_data = []
        status_map = {
            'pending': 'Pending',
            'processing': 'Processing',
            'shipped': 'Shipped',
            'delivered': 'Delivered',
            'cancelled': 'Cancelled',
        }
        for status, label in status_map.items():
            order_status_labels.append(label)
            count = next((o['count'] for o in orders_status_counts if o['status'] == status), 0)
            order_status_data.append(count)

        context = {
            'total_income': total_income,
            'total_products': total_products,
            'total_orders': total_orders,
            'income_labels': income_labels,
            'income_data': income_data,
            'order_status_labels': order_status_labels,
            'order_status_data': order_status_data,
        }
        return render(request, self.template_name, context)


# NEW: AJAX endpoint for date filtering
class SellerDashboardDataView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        seller = get_object_or_404(Seller, user=request.user)
        
        # Get date range from request
        start_date_str = request.GET.get('start')
        end_date_str = request.GET.get('end')
        
        if not start_date_str or not end_date_str:
            return JsonResponse({'error': 'Start and end dates are required'}, status=400)
        
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        except ValueError:
            return JsonResponse({'error': 'Invalid date format'}, status=400)
        
        if start_date > end_date:
            return JsonResponse({'error': 'Start date must be before end date'}, status=400)

        # Filter orders by date range
        filtered_orders = Order.objects.filter(
            items__product__seller=seller,
            order_date__date__gte=start_date,
            order_date__date__lte=end_date
        )
        
        # Calculate filtered total income
        total_income = (
            filtered_orders
            .aggregate(income=Sum('items__price_at_purchase'))['income'] or 0
        )
        
        # Total products (doesn't change with date filter)
        total_products = Product.objects.filter(seller=seller).count()
        
        # Total orders in date range
        total_orders = filtered_orders.distinct().count()

        # Income data grouped by month within the date range
        income_by_month = (
            filtered_orders
            .values('order_date__year', 'order_date__month')
            .annotate(month_income=Sum('items__price_at_purchase'))
            .order_by('order_date__year', 'order_date__month')
        )

        # Generate labels and data for the filtered period
        from calendar import month_name
        income_labels, income_data = [], []
        
        # Generate monthly data for the selected period
        current_date = start_date.replace(day=1)  # Start of the month
        end_month = end_date.replace(day=1)
        
        while current_date <= end_month:
            label = f"{month_name[current_date.month]} {current_date.year}"
            income_labels.append(label)
            
            # Find matching income data
            matching = next(
                (o for o in income_by_month 
                 if o['order_date__year'] == current_date.year 
                 and o['order_date__month'] == current_date.month),
                None
            )
            income_data.append(float(matching['month_income']) if matching and matching['month_income'] else 0)
            
            # Move to next month
            if current_date.month == 12:
                current_date = current_date.replace(year=current_date.year + 1, month=1)
            else:
                current_date = current_date.replace(month=current_date.month + 1)

        # Order status breakdown for the filtered period
        orders_status_counts = (
            filtered_orders
            .values('status')
            .annotate(count=Count('id'))
        )

        # Status mapping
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

        data = {
            'total_income': float(total_income),
            'total_products': total_products,
            'total_orders': total_orders,
            'income_labels': income_labels,
            'income_data': income_data,
            'order_status_labels': order_status_labels,
            'order_status_data': order_status_data,
        }
        
        return JsonResponse(data)


class SellerOrdersListView(LoginRequiredMixin, View):
    template_name = "Product/orders_list.html"

    def get(self, request, *args, **kwargs):
        seller = get_object_or_404(Seller, user=request.user)
        orders = (
            Order.objects
            .filter(items__product__seller=seller)
            .distinct()
            .order_by('-order_date')
        )
        return render(request, self.template_name, {"orders": orders})


class SellerOrderDetailView(LoginRequiredMixin, View):
    template_name = "Product/order_detail.html"

    def get(self, request, pk, *args, **kwargs):
        order = get_object_or_404(Order, pk=pk)
        seller = get_object_or_404(Seller, user=request.user)

        if not order.items.filter(product__seller=seller).exists():
            raise PermissionDenied("You do not have access to this order.")

        seller_items = order.items.filter(product__seller=seller)
        return render(request, self.template_name, {"order": order, "seller_items": seller_items})