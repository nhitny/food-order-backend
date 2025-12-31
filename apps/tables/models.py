import uuid
from django.db import models


class Table(models.Model):
    """Table model for restaurant tables"""
    
    STATUS_CHOICES = [
        ('EMPTY', 'Empty'),
        ('OCCUPIED', 'Occupied'),
        ('PARTIAL', 'Partially Paid'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='EMPTY')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'tables'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} - {self.status}"
    
    def set_occupied(self):
        """Mark table as occupied"""
        self.status = 'OCCUPIED'
        self.save()
    
    def set_partial(self):
        """Mark table as partially paid"""
        self.status = 'PARTIAL'
        self.save()
    
    def set_empty(self):
        """Mark table as empty"""
        self.status = 'EMPTY'
        self.save()
