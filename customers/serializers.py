from rest_framework import serializers
from core.serializers import FieldLevelPermissionMixin
from .models import Customer


class CustomerSerializer(FieldLevelPermissionMixin, serializers.ModelSerializer):
	class Meta:
		model = Customer
		fields = [
			"id",
			"full_name",
			"email",
			"phone",
			"address",
			"created_by",
			"created_at",
			"updated_at",
		]
		read_only_fields = ["id", "created_by", "created_at", "updated_at"]
