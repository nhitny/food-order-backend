from rest_framework import viewsets, status
from rest_framework.response import Response
from .models import User
from .serializers import UserSerializer, UserCreateSerializer


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        return UserSerializer
    
    def list(self, request):
        """List all active users"""
        users = self.queryset.filter(is_active=True)
        serializer = self.get_serializer(users, many=True)
        return Response(serializer.data)
