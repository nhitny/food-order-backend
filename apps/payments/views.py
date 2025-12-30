from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Sum
from django.utils import timezone
from .models import Payment
from .serializers import PaymentSerializer, CheckoutSerializer
from apps.orders.models import OrderSession, OrderGroup


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    
    @action(detail=False, methods=['post'])
    def checkout_total(self, request):
        """Complete payment for entire session or group"""
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        session_id = serializer.validated_data.get('session_id')
        group_id = serializer.validated_data.get('group_id')
        
        if session_id:
            session = get_object_or_404(OrderSession, id=session_id)
            total_amount = session.get_active_items_total()
            
            # Create payment
            payment = Payment.objects.create(
                session=session,
                amount=total_amount,
                payment_method=serializer.validated_data['payment_method'],
                paid_by_id=serializer.validated_data['paid_by'],
                note=serializer.validated_data.get('note', '')
            )
            
            # Close session
            session.status = 'PAID'
            session.closed_at = timezone.now()
            session.save()
            
            # Mark table as empty
            session.table.set_empty()
            
            return Response({
                'payment_id': str(payment.id),
                'total_amount': total_amount,
                'message': 'Payment completed successfully'
            })
        
        elif group_id:
            group = get_object_or_404(OrderGroup, id=group_id)
            
            # Calculate total for all sessions in group
            total_amount = 0
            for session in group.sessions.all():
                total_amount += session.get_active_items_total()
            
            # Create payment
            payment = Payment.objects.create(
                group=group,
                amount=total_amount,
                payment_method=serializer.validated_data['payment_method'],
                paid_by_id=serializer.validated_data['paid_by'],
                note=serializer.validated_data.get('note', '')
            )
            
            # Close all sessions in group
            for session in group.sessions.all():
                session.status = 'PAID'
                session.closed_at = timezone.now()
                session.save()
                session.table.set_empty()
            
            return Response({
                'payment_id': str(payment.id),
                'total_amount': total_amount,
                'message': 'Group payment completed successfully'
            })
        
        return Response(
            {'error': 'Must provide either session_id or group_id'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    @action(detail=False, methods=['post'])
    def checkout_partial(self, request):
        """Partial payment - session remains open"""
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        session_id = serializer.validated_data.get('session_id')
        group_id = serializer.validated_data.get('group_id')
        amount = serializer.validated_data['amount']
        
        if session_id:
            session = get_object_or_404(OrderSession, id=session_id)
            
            # Create payment
            payment = Payment.objects.create(
                session=session,
                amount=amount,
                payment_method=serializer.validated_data['payment_method'],
                paid_by_id=serializer.validated_data['paid_by'],
                note=serializer.validated_data.get('note', '')
            )
            
            # Check if total paid >= total amount
            total_paid = session.payments.aggregate(Sum('amount'))['amount__sum'] or 0
            total_amount = session.get_active_items_total()
            
            if total_paid >= total_amount:
                session.status = 'PAID'
                session.closed_at = timezone.now()
                session.save()
                session.table.set_empty()
                message = 'Full payment completed'
            else:
                message = f'Partial payment received. Remaining: {total_amount - total_paid}đ'
            
            return Response({
                'payment_id': str(payment.id),
                'amount_paid': amount,
                'total_paid': total_paid,
                'total_amount': total_amount,
                'remaining': max(0, total_amount - total_paid),
                'message': message
            })
        
        elif group_id:
            group = get_object_or_404(OrderGroup, id=group_id)
            
            # Create payment
            payment = Payment.objects.create(
                group=group,
                amount=amount,
                payment_method=serializer.validated_data['payment_method'],
                paid_by_id=serializer.validated_data['paid_by'],
                note=serializer.validated_data.get('note', '')
            )
            
            # Calculate totals
            total_paid = group.payments.aggregate(Sum('amount'))['amount__sum'] or 0
            total_amount = sum(s.get_active_items_total() for s in group.sessions.all())
            
            if total_paid >= total_amount:
                for session in group.sessions.all():
                    session.status = 'PAID'
                    session.closed_at = timezone.now()
                    session.save()
                    session.table.set_empty()
                message = 'Full group payment completed'
            else:
                message = f'Partial payment received. Remaining: {total_amount - total_paid}đ'
            
            return Response({
                'payment_id': str(payment.id),
                'amount_paid': amount,
                'total_paid': total_paid,
                'total_amount': total_amount,
                'remaining': max(0, total_amount - total_paid),
                'message': message
            })
        
        return Response(
            {'error': 'Must provide either session_id or group_id'},
            status=status.HTTP_400_BAD_REQUEST
        )
