from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import OrderSession, OrderBatch, OrderItem, OrderGroup
from .serializers import (
    OrderSessionSerializer, OrderBatchSerializer, 
    OrderItemSerializer, OrderItemCreateSerializer, OrderItemUpdateSerializer
)
from apps.tables.models import Table
from apps.items.models import Item


class OrderSessionViewSet(viewsets.ModelViewSet):
    queryset = OrderSession.objects.all()
    serializer_class = OrderSessionSerializer
    
    @action(detail=False, methods=['post'])
    def open(self, request):
        """Open a new session for a table"""
        table_id = request.data.get('table_id')
        user_id = request.data.get('user_id')
        
        table = get_object_or_404(Table, id=table_id)
        
        # Check if table already has an open session
        existing_session = OrderSession.objects.filter(
            table=table,
            status='OPEN'
        ).first()
        
        if existing_session:
            serializer = self.get_serializer(existing_session)
            return Response(serializer.data)
        
        # Create new session
        session = OrderSession.objects.create(
            table=table,
            opened_by_id=user_id
        )
        # Note: Table status remains EMPTY until items are added

        
        serializer = self.get_serializer(session)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'])
    def add_batch(self, request, pk=None):
        """Add a new batch to the session"""
        session = self.get_object()
        user_id = request.data.get('user_id')
        
        if session.status != 'OPEN':
            return Response(
                {'error': 'Session is not open'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        batch = OrderBatch.objects.create(
            session=session,
            created_by_id=user_id
        )
        
        # Mark table as occupied when first batch is added
        if session.table.status == 'EMPTY':
            session.table.set_occupied()
        
        serializer = OrderBatchSerializer(batch)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class OrderBatchViewSet(viewsets.ModelViewSet):
    queryset = OrderBatch.objects.all()
    serializer_class = OrderBatchSerializer
    
    @action(detail=True, methods=['post'])
    def add_item(self, request, pk=None):
        """Add item to batch"""
        batch = self.get_object()
        item_id = request.data.get('item_id')
        quantity = request.data.get('quantity', 1)
        note = request.data.get('note', '')
        
        item = get_object_or_404(Item, id=item_id)
        
        # Create order item with current price
        order_item = OrderItem.objects.create(
            batch=batch,
            item=item,
            quantity=quantity,
            price_at_time=item.price,
            note=note
        )
        
        serializer = OrderItemSerializer(order_item)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class OrderItemViewSet(viewsets.ModelViewSet):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer
    
    def get_serializer_class(self):
        if self.action == 'update' or self.action == 'partial_update':
            return OrderItemUpdateSerializer
        return OrderItemSerializer
    
    def update(self, request, pk=None):
        """Update order item (quantity, note, or status)"""
        order_item = self.get_object()
        serializer = self.get_serializer(order_item, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        # Return full serializer for response
        response_serializer = OrderItemSerializer(order_item)
        return Response(response_serializer.data)
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel an order item"""
        order_item = self.get_object()
        order_item.cancel()
        serializer = OrderItemSerializer(order_item)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def replace(self, request, pk=None):
        """Replace an order item with a new one"""
        old_item = self.get_object()
        new_item_id = request.data.get('new_item_id')
        quantity = request.data.get('quantity', old_item.quantity)
        note = request.data.get('note', old_item.note)
        
        new_item = get_object_or_404(Item, id=new_item_id)
        
        # Mark old item as replaced
        old_item.replace()
        
        # Create new order item
        new_order_item = OrderItem.objects.create(
            batch=old_item.batch,
            item=new_item,
            quantity=quantity,
            price_at_time=new_item.price,
            note=note
        )
        
        serializer = OrderItemSerializer(new_order_item)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
