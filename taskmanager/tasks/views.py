# tasks/views.py
from rest_framework import generics, viewsets, permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.models import User
from .models import Task
from .serializers import UserSerializer, TaskSerializer

# View for User Registration
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (permissions.AllowAny,)
    serializer_class = UserSerializer

# ViewSet for Task operations
class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        
        return self.request.user.tasks.all().order_by('-created_at')

    def perform_create(self, serializer):
        
        serializer.save(owner=self.request.user)