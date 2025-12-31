from rest_framework import serializers
from .models import OrderSession, OrderBatch, OrderItem, OrderGroup
from apps.items.serializers import ItemSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    item_details = ItemSerializer(source='item', read_only=True)
    subtotal = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True, source='get_subtotal')
    
    class Meta:
        model = OrderItem
        fields = ['id', 'batch', 'item', 'item_details', 'quantity', 'price_at_time', 
                  'note', 'status', 'subtotal', 'is_paid', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class OrderItemCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['item', 'quantity', 'note']


class OrderItemUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['quantity', 'note', 'status']


class OrderBatchSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = OrderBatch
        fields = ['id', 'session', 'created_by', 'created_at', 'items']
        read_only_fields = ['id', 'created_at']


class OrderSessionSerializer(serializers.ModelSerializer):
    batches = OrderBatchSerializer(many=True, read_only=True)
    total_amount = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True, source='get_active_items_total')
    remaining_amount = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True, source='get_remaining_amount')
    paid_amount = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True, source='get_paid_amount')
    table_name = serializers.CharField(source='table.name', read_only=True)
    
    class Meta:
        model = OrderSession
        fields = ['id', 'table', 'table_name', 'group', 'opened_by', 'status', 
                  'opened_at', 'closed_at', 'batches', 'total_amount', 'remaining_amount', 'paid_amount']
        read_only_fields = ['id', 'opened_at', 'closed_at']


class OrderGroupSerializer(serializers.ModelSerializer):
    sessions = OrderSessionSerializer(many=True, read_only=True)
    
    class Meta:
        model = OrderGroup
        fields = ['id', 'created_at', 'sessions']
        read_only_fields = ['id', 'created_at']
