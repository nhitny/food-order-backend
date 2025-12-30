import uuid
from django.db import models
from apps.orders.models import OrderSession, OrderGroup
from apps.users.models import User


class Payment(models.Model):
    """Payment model"""
    
    METHOD_CHOICES = [
        ('CASH', 'Cash'),
        ('TRANSFER', 'Transfer'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(OrderSession, on_delete=models.CASCADE, null=True, blank=True, related_name='payments')
    group = models.ForeignKey(OrderGroup, on_delete=models.CASCADE, null=True, blank=True, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=10, choices=METHOD_CHOICES, default='CASH')
    paid_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='processed_payments')
    paid_at = models.DateTimeField(auto_now_add=True)
    note = models.TextField(blank=True, null=True)
    
    class Meta:
        db_table = 'payments'
        ordering = ['-paid_at']
    
    def __str__(self):
        target = self.session or self.group
        return f"Payment {self.amount}đ - {target}"
