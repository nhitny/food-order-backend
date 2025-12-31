import uuid
from django.db import models
from django.db.models import Sum, F
from apps.tables.models import Table
from apps.users.models import User
from apps.items.models import Item


class OrderGroup(models.Model):
    """Group for merged tables"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'order_groups'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Group {self.id}"


class OrderSession(models.Model):
    """Order session for a table visit"""
    
    STATUS_CHOICES = [
        ('OPEN', 'Open'),
        ('PAID', 'Paid'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    table = models.ForeignKey(Table, on_delete=models.CASCADE, related_name='sessions')
    group = models.ForeignKey(OrderGroup, on_delete=models.SET_NULL, null=True, blank=True, related_name='sessions')
    opened_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='opened_sessions')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='OPEN')
    opened_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'order_sessions'
        ordering = ['-opened_at']
    
    def __str__(self):
        return f"Session {self.table.name} - {self.status}"
    
    def get_total_amount(self):
        """Calculate total amount for this session"""
        total = self.batches.aggregate(
            total=Sum(F('items__quantity') * F('items__price_at_time'))
        )['total'] or 0
        return total
    
    def get_active_items_total(self):
        """Calculate total for active items only"""
        from apps.orders.models import OrderItem
        total = OrderItem.objects.filter(
            batch__session=self,
            status='ACTIVE'
        ).aggregate(
            total=Sum(F('quantity') * F('price_at_time'))
        )['total'] or 0
        return total

    def get_remaining_amount(self):
        """Calculate total amount remaining to be paid"""
        from apps.orders.models import OrderItem
        total = OrderItem.objects.filter(
            batch__session=self,
            status='ACTIVE',
            is_paid=False
        ).aggregate(
            total=Sum(F('quantity') * F('price_at_time'))
        )['total'] or 0
        return total

    def get_paid_amount(self):
        """Calculate total amount already paid"""
        from apps.orders.models import OrderItem
        total = OrderItem.objects.filter(
            batch__session=self,
            status='ACTIVE',
            is_paid=True
        ).aggregate(
            total=Sum(F('quantity') * F('price_at_time'))
        )['total'] or 0
        return total


class OrderBatch(models.Model):
    """Each time customer orders more items"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(OrderSession, on_delete=models.CASCADE, related_name='batches')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_batches')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'order_batches'
        ordering = ['created_at']
    
    def __str__(self):
        return f"Batch {self.created_at.strftime('%H:%M')} - {self.session.table.name}"


class OrderItem(models.Model):
    """Individual order item"""
    
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('CANCELLED', 'Cancelled'),
        ('REPLACED', 'Replaced'),
        ('REFUNDED', 'Refunded'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    batch = models.ForeignKey(OrderBatch, on_delete=models.CASCADE, related_name='items')
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='order_items')
    quantity = models.IntegerField(default=1)
    price_at_time = models.DecimalField(max_digits=10, decimal_places=2)
    note = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='ACTIVE')
    is_paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'order_items'
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.item.name} x{self.quantity} - {self.status}"
    
    def get_subtotal(self):
        """Calculate subtotal for this item"""
        if self.status == 'ACTIVE':
            return self.quantity * self.price_at_time
        return 0
    
    def cancel(self):
        """Cancel this order item"""
        self.status = 'CANCELLED'
        self.save()
    
    def replace(self):
        """Mark as replaced"""
        self.status = 'REPLACED'
        self.save()
