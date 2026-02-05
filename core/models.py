from django.db import models
from django.contrib.auth.models import User


class Role(models.Model):
	"""Role với lưu policy dạng JSON"""
	name = models.CharField(max_length=100, unique=True)
	description = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self) -> str:
		return self.name

	class Meta:
		verbose_name = "Role"
		verbose_name_plural = "Roles"


class Policy(models.Model):
	"""Policy statements theo AWS style - Reusable"""
	name = models.CharField(max_length=255, unique=True)
	description = models.TextField(blank=True)
	statements = models.JSONField(default=list, help_text="AWS-style policy statements with namespace format")
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self) -> str:
		return self.name

	class Meta:
		verbose_name = "Policy"
		verbose_name_plural = "Policies"


class RolePolicy(models.Model):
	"""ManyToMany relationship between Role and Policy"""
	role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="policies")
	policy = models.ForeignKey(Policy, on_delete=models.CASCADE, related_name="roles")
	assigned_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		unique_together = ("role", "policy")
		verbose_name = "Role Policy"
		verbose_name_plural = "Role Policies"

	def __str__(self) -> str:
		return f"{self.role.name} → {self.policy.name}"


class UserRole(models.Model):
	"""ManyToMany relationship between User and Role"""
	user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_roles")
	role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_users")
	assigned_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		unique_together = ("user", "role")
		verbose_name = "User Role"
		verbose_name_plural = "User Roles"

	def __str__(self) -> str:
		return f"{self.user.username} - {self.role.name}"
