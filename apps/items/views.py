from rest_framework import viewsets, status
from rest_framework.response import Response
from django.core.cache import cache
from .models import Item
from .serializers import ItemSerializer


class ItemViewSet(viewsets.ModelViewSet):
    queryset = Item.objects.all()
    serializer_class = ItemSerializer
    
    def list(self, request):
        """List all active items with caching"""
        item_type = request.query_params.get('type', None)
        cache_key = f'items_list_{item_type}' if item_type else 'items_list_all'
        
        cached_data = cache.get(cache_key)
        if cached_data:
            return Response(cached_data)
        
        items = self.queryset.filter(is_active=True)
        if item_type:
            items = items.filter(type=item_type)
        
        serializer = self.get_serializer(items, many=True)
        cache.set(cache_key, serializer.data, 300)  # Cache for 5 minutes
        return Response(serializer.data)
    
    def create(self, request):
        """Create new item and invalidate cache"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        self._invalidate_cache()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    def update(self, request, pk=None):
        """Update item and invalidate cache"""
        item = self.get_object()
        serializer = self.get_serializer(item, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        self._invalidate_cache()
        return Response(serializer.data)
    
    def _invalidate_cache(self):
        """Invalidate all item caches"""
        cache.delete('items_list_all')
        cache.delete('items_list_FOOD')
        cache.delete('items_list_DRINK')
        cache.delete('items_list_EXTRA')
