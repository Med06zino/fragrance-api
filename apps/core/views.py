from django.db.models import Sum, Count
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser, AllowAny
from apps.orders.models import Order
from apps.products.models import Product
from apps.accounts.models import User
from apps.inventory.models import StockMovement


class HealthView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({'status': 'ok', 'service': 'MOMO FRAGRANCE API'})


class DashboardStatsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        now = timezone.now()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        orders = Order.objects.all()
        month_orders = orders.filter(created_at__gte=month_start)
        revenue = orders.filter(status__in=['confirmed', 'processing', 'shipped', 'delivered']).aggregate(
            total=Sum('total_amount')
        )['total'] or 0
        month_revenue = month_orders.filter(status__in=['confirmed', 'processing', 'shipped', 'delivered']).aggregate(
            total=Sum('total_amount')
        )['total'] or 0
        low_stock = StockMovement.low_stock_product_ids()
        recent_orders = orders.order_by('-created_at')[:5].values(
            'id', 'reference', 'customer_name', 'total_amount', 'status', 'created_at'
        )
        status_counts = list(orders.values('status').annotate(count=Count('id')))
        return Response({
            'revenue_total': revenue,
            'revenue_month': month_revenue,
            'orders_total': orders.count(),
            'orders_month': month_orders.count(),
            'customers_total': User.objects.filter(is_staff=False).count(),
            'products_total': Product.objects.count(),
            'low_stock_count': len(low_stock),
            'recent_orders': list(recent_orders),
            'status_counts': status_counts,
        })
