from rest_framework import serializers


class RevenueReportSerializer(serializers.Serializer):
    date = serializers.DateField(required=False)
    total_revenue = serializers.DecimalField(max_digits=10, decimal_places=2)
    total_orders = serializers.IntegerField()
    payment_method_breakdown = serializers.DictField()


class ItemRevenueSerializer(serializers.Serializer):
    item_name = serializers.CharField()
    item_type = serializers.CharField()
    quantity_sold = serializers.IntegerField()
    total_revenue = serializers.DecimalField(max_digits=10, decimal_places=2)
