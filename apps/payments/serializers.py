from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id', 'session', 'group', 'amount', 'payment_method', 
                  'paid_by', 'paid_at', 'note']
        read_only_fields = ['id', 'paid_at']


class CheckoutSerializer(serializers.Serializer):
    session_id = serializers.UUIDField(required=False, allow_null=True)
    group_id = serializers.UUIDField(required=False, allow_null=True)
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    payment_method = serializers.ChoiceField(choices=['CASH', 'TRANSFER'])
    paid_by = serializers.UUIDField()
    note = serializers.CharField(required=False, allow_blank=True)
