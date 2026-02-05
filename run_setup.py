#!/usr/bin/env python
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import Role, Policy, UserRole

# Lấy admin user (hoặc tạo mới)
admin_user = User.objects.filter(username='admin').first()
if not admin_user:
	admin_user = User.objects.create_superuser('admin', 'admin@test.com', 'admin123')
	print(f"✓ Created admin user: {admin_user.username}")
else:
	print(f"✓ Admin user exists: {admin_user.username}")

# Tạo role "admin"
admin_role, created = Role.objects.get_or_create(
	name='admin',
	defaults={'description': 'Administrator with full access'}
)
print(f"{'✓ Created' if created else '✓ Exists'} role: {admin_role.name}")

# Tạo policy cho admin role
admin_policy, created = Policy.objects.get_or_create(
	role=admin_role,
	defaults={
		'statements': [
			{
				'Effect': 'Allow',
				'Action': ['view', 'create', 'change', 'delete'],
				'Resource': 'customer',
				'Condition': {
					'StringEquals': {'user.role': 'admin'}
				}
			},
			{
				'Effect': 'Allow',
				'Action': ['view', 'create', 'change', 'delete'],
				'Resource': 'user',
				'Condition': {
					'StringEquals': {'user.role': 'admin'}
				}
			}
		]
	}
)
print(f"{'✓ Created' if created else '✓ Exists'} policy for role: {admin_role.name}")

# Gán role admin cho admin user
user_role, created = UserRole.objects.get_or_create(
	user=admin_user,
	role=admin_role
)
print(f"{'✓ Assigned' if created else '✓ Already assigned'} role {admin_role.name} to user {admin_user.username}")


# Tạo role "staff"
staff_role, created = Role.objects.get_or_create(
	name='staff',
	defaults={'description': 'Staff with limited access'}
)
print(f"{'✓ Created' if created else '✓ Exists'} role: {staff_role.name}")

# Tạo policy cho staff role (không có quyền delete)
staff_policy, created = Policy.objects.get_or_create(
	role=staff_role,
	defaults={
		'statements': [
			{
				'Effect': 'Allow',
				'Action': ['view', 'create', 'change'],
				'Resource': 'customer',
				'Condition': {
					'StringEquals': {'user.role': 'staff'}
				}
			},
			{
				'Effect': 'Deny',
				'Action': ['delete'],
				'Resource': 'customer',
				'Condition': {
					'StringEquals': {'user.role': 'staff'}
				}
			},
			{
				'Effect': 'Allow',
				'Action': ['view'],
				'Resource': 'user',
				'Condition': {
					'StringEquals': {'user.role': 'staff'}
				}
			}
		]
	}
)
print(f"{'✓ Created' if created else '✓ Exists'} policy for role: {staff_role.name}")

# Tạo user "staff_user"
staff_user = User.objects.filter(username='staff_user').first()
if not staff_user:
	staff_user = User.objects.create_user('staff_user', 'staff@test.com', 'staff123')
	print(f"✓ Created user: {staff_user.username}")
else:
	print(f"✓ User exists: {staff_user.username}")

# Gán role staff cho staff_user
user_role, created = UserRole.objects.get_or_create(
	user=staff_user,
	role=staff_role
)
print(f"{'✓ Assigned' if created else '✓ Already assigned'} role {staff_role.name} to user {staff_user.username}")

print("\n" + "="*50)
print("Setup complete!")
print("="*50)
print("\nTest credentials:")
print(f"Admin: {admin_user.username} / admin123")
print(f"Staff: {staff_user.username} / staff123")
print("\nAPI endpoints to test:")
print("- POST /api/token/ - Get JWT token")
print("- GET /api/roles/ - List roles")
print("- GET /api/policies/ - List policies")
print("- GET /api/users/ - List users (requires token + role)")
print("- POST /api/users/ - Create user (requires token + admin role)")
print("- GET /api/customers/ - List customers (requires token + role)")
print("- POST /api/customers/ - Create customer (requires token + role)")
