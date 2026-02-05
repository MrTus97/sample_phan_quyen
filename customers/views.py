from rest_framework import viewsets

from .models import Customer
from .serializers import CustomerSerializer
from core.permissions import CustomAccessPolicy


class CustomerViewSet(viewsets.ModelViewSet):
	queryset = Customer.objects.all().order_by("-id")
	serializer_class = CustomerSerializer
	permission_classes = [CustomAccessPolicy]

	def perform_create(self, serializer):
		serializer.save(created_by=self.request.user)
