from django.contrib import admin
from .models import Role, Policy, UserRole, RolePolicy


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
	list_display = ("name", "description", "created_at")
	search_fields = ("name",)
	ordering = ("-created_at",)


@admin.register(Policy)
class PolicyAdmin(admin.ModelAdmin):
	list_display = ("name", "description", "created_at", "updated_at")
	search_fields = ("name",)
	ordering = ("-created_at",)


@admin.register(RolePolicy)
class RolePolicyAdmin(admin.ModelAdmin):
	list_display = ("role", "policy", "assigned_at")
	search_fields = ("role__name", "policy__name")
	list_filter = ("role__name", "policy__name", "assigned_at")
	ordering = ("-assigned_at",)


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
	list_display = ("user", "role", "assigned_at")
	search_fields = ("user__username", "role__name")
	list_filter = ("role__name", "assigned_at")
	ordering = ("-assigned_at",)
