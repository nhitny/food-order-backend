from django.contrib import admin
from apps.users.models import User
from apps.tables.models import Table
from apps.items.models import Item
from apps.orders.models import OrderSession, OrderBatch, OrderItem, OrderGroup
from apps.payments.models import Payment


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'name', 'role', 'is_active', 'created_at']
    list_filter = ['role', 'is_active']
    search_fields = ['username', 'name']


@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ['name', 'status', 'is_active', 'created_at']
    list_filter = ['status', 'is_active']
    search_fields = ['name']


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'type', 'price', 'is_active', 'created_at']
    list_filter = ['type', 'is_active']
    search_fields = ['name']


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['price_at_time', 'created_at']


class OrderBatchInline(admin.TabularInline):
    model = OrderBatch
    extra = 0
    readonly_fields = ['created_at']


@admin.register(OrderSession)
class OrderSessionAdmin(admin.ModelAdmin):
    list_display = ['id', 'table', 'status', 'opened_by', 'opened_at', 'closed_at']
    list_filter = ['status', 'opened_at']
    search_fields = ['table__name']
    inlines = [OrderBatchInline]


@admin.register(OrderBatch)
class OrderBatchAdmin(admin.ModelAdmin):
    list_display = ['id', 'session', 'created_by', 'created_at']
    list_filter = ['created_at']
    inlines = [OrderItemInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'item', 'quantity', 'price_at_time', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['item__name', 'note']


@admin.register(OrderGroup)
class OrderGroupAdmin(admin.ModelAdmin):
    list_display = ['id', 'created_at']
    list_filter = ['created_at']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'amount', 'payment_method', 'paid_by', 'paid_at']
    list_filter = ['payment_method', 'paid_at']
    search_fields = ['note']
