import uuid
from django.db import models


class Item(models.Model):
    """Menu item model"""
    
    TYPE_CHOICES = [
        ('FOOD', 'Food'),
        ('DRINK', 'Drink'),
        ('EXTRA', 'Extra'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'items'
        ordering = ['type', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.type}) - {self.price}đ"
