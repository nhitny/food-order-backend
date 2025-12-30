from django.urls import path
from .views import RevenueByDateView, RevenueByItemView

urlpatterns = [
    path('revenue/by-date/', RevenueByDateView.as_view(), name='revenue-by-date'),
    path('revenue/by-item/', RevenueByItemView.as_view(), name='revenue-by-item'),
]
