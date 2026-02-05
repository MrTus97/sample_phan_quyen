from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404

from .models import Role, Policy, UserRole, RolePolicy
from .serializers import (
	RoleSerializer,
	PolicySerializer,
	UserRoleSerializer,
	RolePolicySerializer,
	UserSerializer,
)
from .permissions import CustomAccessPolicy


# ============ ViewSets ============

class RoleViewSet(viewsets.ModelViewSet):
	queryset = Role.objects.all()
	serializer_class = RoleSerializer


class PolicyViewSet(viewsets.ModelViewSet):
	queryset = Policy.objects.all()
	serializer_class = PolicySerializer


class RolePolicyViewSet(viewsets.ModelViewSet):
	serializer_class = RolePolicySerializer
	
	def get_queryset(self):
		role_id = self.request.query_params.get("role_id")
		if role_id:
			return RolePolicy.objects.filter(role_id=role_id)
		return RolePolicy.objects.all()
	
	def perform_create(self, serializer):
		serializer.save()


class UserRoleViewSet(viewsets.ModelViewSet):
	serializer_class = UserRoleSerializer

	def get_queryset(self):
		user_id = self.request.query_params.get("user_id")
		if user_id:
			return UserRole.objects.filter(user_id=user_id)
		return UserRole.objects.all()

	def perform_create(self, serializer):
		serializer.save(user=self.request.user)


# ============ APIViews for User CRUD ============


class ListCreateUserView(APIView):
	"""List users and create new user"""
	permission_classes = [IsAuthenticated, CustomAccessPolicy]
	serializer_class = UserSerializer
	resource_name = "user"

	def get(self, request):
		"""GET /api/users/ - List all users"""
		users = User.objects.all()
		serializer = UserSerializer(users, many=True, context={"request": request, "view": self})
		return Response(serializer.data)

	def post(self, request):
		"""POST /api/users/ - Create new user"""
		serializer = UserSerializer(data=request.data, context={"request": request, "view": self})
		if serializer.is_valid():
			serializer.save()
			return Response(serializer.data, status=status.HTTP_201_CREATED)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DetailUserView(APIView):
	"""Retrieve, update, delete a specific user"""
	permission_classes = [IsAuthenticated, CustomAccessPolicy]
	serializer_class = UserSerializer
	resource_name = "user"

	def get(self, request, user_id):
		"""GET /api/users/{id}/ - Get user detail"""
		user = get_object_or_404(User, id=user_id)
		serializer = UserSerializer(user, context={"request": request, "view": self})
		return Response(serializer.data)

	def put(self, request, user_id):
		"""PUT /api/users/{id}/ - Update user"""
		user = get_object_or_404(User, id=user_id)
		serializer = UserSerializer(user, data=request.data, partial=False, context={"request": request, "view": self})
		if serializer.is_valid():
			serializer.save()
			return Response(serializer.data)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

	def patch(self, request, user_id):
		"""PATCH /api/users/{id}/ - Partial update user"""
		user = get_object_or_404(User, id=user_id)
		serializer = UserSerializer(user, data=request.data, partial=True, context={"request": request, "view": self})
		if serializer.is_valid():
			serializer.save()
			return Response(serializer.data)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

	def delete(self, request, user_id):
		"""DELETE /api/users/{id}/ - Delete user"""
		user = get_object_or_404(User, id=user_id)
		user.delete()
		return Response(status=status.HTTP_204_NO_CONTENT)
