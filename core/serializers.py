from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Role, Policy, UserRole, RolePolicy
from .permissions import CustomAccessPolicy


class FieldLevelPermissionMixin:
	"""Filter fields and validate payloads based on policy field rules"""

	def _get_allowed_fields(self, action, obj=None):
		request = self.context.get("request")
		view = self.context.get("view")
		if not request or not view:
			return set(self.fields.keys())

		policy = CustomAccessPolicy()
		return policy.get_allowed_fields(request, view, list(self.fields.keys()), obj=obj, action=action)

	def to_representation(self, instance):
		data = super().to_representation(instance)
		request = self.context.get("request")
		view = self.context.get("view")
		if not request or not view:
			return data

		policy = CustomAccessPolicy()
		action = policy._get_action_name(request, view)
		allowed = policy.get_allowed_fields(request, view, list(data.keys()), obj=instance, action=action)
		if not allowed:
			return {}
		return {key: value for key, value in data.items() if key in allowed}

	def validate(self, attrs):
		attrs = super().validate(attrs) if hasattr(super(), "validate") else attrs
		request = self.context.get("request")
		view = self.context.get("view")
		if not request or not view:
			return attrs

		policy = CustomAccessPolicy()
		action = policy._get_action_name(request, view)
		allowed = policy.get_allowed_fields(request, view, list(self.fields.keys()), obj=self.instance, action=action)
		if not allowed and attrs:
			raise serializers.ValidationError("No fields are allowed for this action.")

		disallowed = [field for field in attrs.keys() if field not in allowed]
		if disallowed:
			raise serializers.ValidationError({field: "Field not allowed by policy." for field in disallowed})

		return attrs


class UserRoleDetailSerializer(serializers.ModelSerializer):
	role_name = serializers.CharField(source="role.name", read_only=True)

	class Meta:
		model = UserRole
		fields = ["id", "role_name", "assigned_at"]
		read_only_fields = ["id", "assigned_at"]


class UserSerializer(FieldLevelPermissionMixin, serializers.ModelSerializer):
	"""Serializer for User - exclude password"""
	user_roles = UserRoleDetailSerializer(many=True, read_only=True)
	password = serializers.CharField(write_only=True, required=False)

	class Meta:
		model = User
		fields = ["id", "username", "email", "first_name", "last_name", "is_active", "is_staff", "is_superuser", "user_roles", "password"]
		read_only_fields = ["id"]

	def create(self, validated_data):
		password = validated_data.pop("password", None)
		user = User.objects.create_user(**validated_data)
		if password:
			user.set_password(password)
			user.save()
		return user

	def update(self, instance, validated_data):
		password = validated_data.pop("password", None)
		for attr, value in validated_data.items():
			setattr(instance, attr, value)
		if password:
			instance.set_password(password)
		instance.save()
		return instance


class PolicySerializer(serializers.ModelSerializer):
	class Meta:
		model = Policy
		fields = ["id", "name", "description", "statements", "created_at", "updated_at"]
		read_only_fields = ["id", "created_at", "updated_at"]


class RolePolicySerializer(serializers.ModelSerializer):
	policy_detail = PolicySerializer(source="policy", read_only=True)
	policy_id = serializers.IntegerField(write_only=True)

	class Meta:
		model = RolePolicy
		fields = ["id", "policy", "policy_id", "policy_detail", "assigned_at"]
		read_only_fields = ["id", "policy", "assigned_at"]


class RoleSerializer(serializers.ModelSerializer):
	policies = RolePolicySerializer(many=True, read_only=True)

	class Meta:
		model = Role
		fields = ["id", "name", "description", "policies", "created_at", "updated_at"]
		read_only_fields = ["id", "created_at", "updated_at"]


class UserRoleSerializer(serializers.ModelSerializer):
	role = RoleSerializer(read_only=True)
	role_id = serializers.IntegerField(write_only=True)

	class Meta:
		model = UserRole
		fields = ["id", "user", "role", "role_id", "assigned_at"]
		read_only_fields = ["id", "user", "assigned_at"]
