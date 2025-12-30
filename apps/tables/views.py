from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.cache import cache
from .models import Table
from .serializers import TableSerializer
from apps.orders.models import OrderGroup, OrderSession


class TableViewSet(viewsets.ModelViewSet):
    queryset = Table.objects.all()
    serializer_class = TableSerializer
    
    def list(self, request):
        """List all active tables with caching"""
        cache_key = 'tables_list'
        cached_data = cache.get(cache_key)
        
        if cached_data:
            return Response(cached_data)
        
        tables = self.queryset.filter(is_active=True)
        serializer = self.get_serializer(tables, many=True)
        cache.set(cache_key, serializer.data, 60)  # Cache for 1 minute
        return Response(serializer.data)
    
    def create(self, request):
        """Create new table and invalidate cache"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        cache.delete('tables_list')
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    def update(self, request, pk=None):
        """Update table and invalidate cache"""
        table = self.get_object()
        serializer = self.get_serializer(table, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        cache.delete('tables_list')
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def merge(self, request):
        """Merge multiple tables into a group"""
        table_ids = request.data.get('table_ids', [])
        
        if len(table_ids) < 2:
            return Response(
                {'error': 'Need at least 2 tables to merge'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get all open sessions for these tables
        sessions = OrderSession.objects.filter(
            table_id__in=table_ids,
            status='OPEN'
        )
        
        if sessions.count() != len(table_ids):
            return Response(
                {'error': 'All tables must have open sessions'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create order group
        group = OrderGroup.objects.create()
        
        # Assign all sessions to this group
        sessions.update(group=group)
        
        return Response({
            'group_id': str(group.id),
            'message': f'Merged {len(table_ids)} tables successfully'
        })
