from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import OrderSessionViewSet, OrderBatchViewSet, OrderItemViewSet

router = DefaultRouter()
router.register(r'sessions', OrderSessionViewSet, basename='session')
router.register(r'batches', OrderBatchViewSet, basename='batch')
router.register(r'items', OrderItemViewSet, basename='orderitem')

urlpatterns = [
    path('', include(router.urls)),
]
