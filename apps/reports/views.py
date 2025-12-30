from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Sum, Count, F, Q
from django.db.models.functions import TruncDate
from datetime import datetime, timedelta
from apps.payments.models import Payment
from apps.orders.models import OrderItem
from .serializers import RevenueReportSerializer, ItemRevenueSerializer


class RevenueByDateView(APIView):
    """Get revenue report by date range"""
    
    def get(self, request):
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if not start_date or not end_date:
            # Default to last 30 days
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=30)
        else:
            start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        # Get payments in date range
        payments = Payment.objects.filter(
            paid_at__date__gte=start_date,
            paid_at__date__lte=end_date
        )
        
        # Aggregate by date
        daily_revenue = payments.annotate(
            date=TruncDate('paid_at')
        ).values('date').annotate(
            total_revenue=Sum('amount'),
            total_orders=Count('id')
        ).order_by('date')
        
        # Get payment method breakdown
        method_breakdown = payments.values('payment_method').annotate(
            total=Sum('amount')
        )
        
        method_dict = {item['payment_method']: float(item['total']) for item in method_breakdown}
        
        # Calculate totals
        total_revenue = payments.aggregate(Sum('amount'))['amount__sum'] or 0
        total_orders = payments.count()
        
        return Response({
            'start_date': start_date,
            'end_date': end_date,
            'total_revenue': total_revenue,
            'total_orders': total_orders,
            'payment_method_breakdown': method_dict,
            'daily_breakdown': list(daily_revenue)
        })


class RevenueByItemView(APIView):
    """Get revenue report by item type"""
    
    def get(self, request):
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        item_type = request.query_params.get('type')  # FOOD, DRINK, EXTRA
        
        if not start_date or not end_date:
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=30)
        else:
            start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        # Get order items from paid sessions in date range
        order_items = OrderItem.objects.filter(
            batch__session__status='PAID',
            batch__session__closed_at__date__gte=start_date,
            batch__session__closed_at__date__lte=end_date,
            status='ACTIVE'
        )
        
        if item_type:
            order_items = order_items.filter(item__type=item_type)
        
        # Aggregate by item
        item_revenue = order_items.values(
            'item__name',
            'item__type'
        ).annotate(
            quantity_sold=Sum('quantity'),
            total_revenue=Sum(F('quantity') * F('price_at_time'))
        ).order_by('-total_revenue')
        
        # Format response
        results = [{
            'item_name': item['item__name'],
            'item_type': item['item__type'],
            'quantity_sold': item['quantity_sold'],
            'total_revenue': float(item['total_revenue'])
        } for item in item_revenue]
        
        # Calculate totals by type
        type_totals = order_items.values('item__type').annotate(
            total_revenue=Sum(F('quantity') * F('price_at_time')),
            total_quantity=Sum('quantity')
        )
        
        type_breakdown = {
            item['item__type']: {
                'revenue': float(item['total_revenue']),
                'quantity': item['total_quantity']
            }
            for item in type_totals
        }
        
        return Response({
            'start_date': start_date,
            'end_date': end_date,
            'item_type_filter': item_type,
            'type_breakdown': type_breakdown,
            'items': results
        })
