from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Sum
from django.utils import timezone
from .models import Payment
from .serializers import PaymentSerializer, CheckoutSerializer
from apps.orders.models import OrderSession, OrderGroup, OrderItem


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
            total_amount = session.get_remaining_amount()
            
            # Create payment
            payment = Payment.objects.create(
                session=session,
                amount=total_amount,
                payment_method=serializer.validated_data['payment_method'],
                paid_by_id=serializer.validated_data['paid_by'],
                note=serializer.validated_data.get('note', '')
            )
            
            # Mark all unpaid items as paid
            OrderItem.objects.filter(
                batch__session=session,
                is_paid=False,
                status='ACTIVE'
            ).update(is_paid=True)
            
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

    @action(detail=False, methods=['post'])
    def checkout_items(self, request):
        """Checkout specific items with quantities"""
        session_id = request.data.get('session_id')
        items_payload = request.data.get('items', []) # List of {id: uuid, quantity: int}
        payment_method = request.data.get('payment_method', 'CASH')
        paid_by_id = request.data.get('paid_by')
        
        if not session_id or not items_payload:
            return Response({'error': 'Missing session_id or items'}, status=status.HTTP_400_BAD_REQUEST)

        session = get_object_or_404(OrderSession, id=session_id)
        
        total_amount = 0
        
        # Process items
        for item_data in items_payload:
            item_id = item_data.get('id')
            pay_qty = int(item_data.get('quantity', 0))
            
            if pay_qty <= 0:
                continue
                
            try:
                order_item = OrderItem.objects.get(id=item_id, batch__session=session, is_paid=False)
                
                if pay_qty >= order_item.quantity:
                    # Pay fully
                    order_item.is_paid = True
                    order_item.save()
                    total_amount += (order_item.quantity * order_item.price_at_time)
                else:
                    # Partial pay - SPLIT ITEM
                    # 1. Calculate cost for paid part
                    total_amount += (pay_qty * order_item.price_at_time)
                    
                    # 2. Reduce quantity of the original (unpaid) item
                    order_item.quantity -= pay_qty
                    order_item.save()
                    
                    # 3. Create new PAID item with the paid quantity
                    OrderItem.objects.create(
                        batch=order_item.batch,
                        item=order_item.item,
                        quantity=pay_qty,
                        price_at_time=order_item.price_at_time,
                        note=order_item.note,
                        status=order_item.status,
                        is_paid=True
                    )
            except OrderItem.DoesNotExist:
                continue
             
        if total_amount == 0:
             return Response({'error': 'No items processed'}, status=status.HTTP_400_BAD_REQUEST)
            
        # Create payment
        payment = Payment.objects.create(
            session=session,
            amount=total_amount,
            payment_method=payment_method,
            paid_by_id=paid_by_id
        )
        
        # Check remaining unpaid items in session
        remaining_items = OrderItem.objects.filter(
            batch__session=session,
            is_paid=False,
            status='ACTIVE'
        ).exists()
        
        if not remaining_items:
            # All paid
            session.status = 'PAID'
            session.closed_at = timezone.now()
            session.save()
            session.table.set_empty()
            message = 'All items paid. Session closed.'
        else:
            # Partial payment
            if session.table.status != 'PARTIAL':
                session.table.set_partial()
            message = 'Items paid successfully.'
            
        return Response({
            'payment_id': str(payment.id),
            'amount_paid': total_amount,
            'message': message
        })
