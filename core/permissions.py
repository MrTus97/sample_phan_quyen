from fnmatch import fnmatch
from rest_framework.permissions import BasePermission
from .models import UserRole


class PolicyConditionEvaluator:
	"""Evaluate policy conditions and matching logic"""

	def __init__(self, resolver):
		self._resolver = resolver
		self._handlers = {
			"stringequals": self._check_string_equals,
			"stringnotequals": self._check_string_not_equals,
			"stringlike": self._check_string_like,
			"stringnotlike": self._check_string_not_like,
			"in": self._check_in,
			"notin": self._check_not_in,
			"numericequals": self._check_numeric_equals,
			"numericnotequals": self._check_numeric_not_equals,
			"numericgreaterthan": self._check_numeric_greater_than,
			"numericgreaterthanequals": self._check_numeric_greater_than_equals,
			"numericlessthan": self._check_numeric_less_than,
			"numericlessthanequals": self._check_numeric_less_than_equals,
			"bool": self._check_bool,
			"null": self._check_null,
		}

	def evaluate(self, conditions, request, obj=None):
		if not conditions:
			return True

		and_conditions = conditions.get("And") if isinstance(conditions, dict) else None
		or_conditions = conditions.get("Or") if isinstance(conditions, dict) else None

		if and_conditions is not None:
			if not isinstance(and_conditions, list):
				return False
			for and_item in and_conditions:
				if not self.evaluate(and_item, request, obj):
					return False

		if or_conditions is not None:
			if not isinstance(or_conditions, list):
				return False
			if not any(self.evaluate(or_item, request, obj) for or_item in or_conditions):
				return False

		for cond_type, cond_dict in conditions.items():
			if cond_type in ["And", "Or"]:
				continue
			cond_name = cond_type.lower()
			handler = self._handlers.get(cond_name)
			if handler and not handler(cond_dict, request, obj):
				return False

		return True

	def match_any(self, patterns, value):
		for pattern in patterns:
			if pattern == "*" or fnmatch(value, pattern):
				return True
		return False

	def match_like(self, actual_value, expected_value):
		if actual_value is None:
			return False
		if isinstance(actual_value, list):
			return any(fnmatch(str(v), str(expected_value)) for v in actual_value)
		return fnmatch(str(actual_value), str(expected_value))

	def _resolve_value(self, path, request, obj=None):
		return self._resolver(path, request, obj)

	def _compare_values(self, actual_value, expected_value, equals=True):
		if isinstance(actual_value, list):
			matched = expected_value in actual_value
			return matched if equals else not matched
		return (actual_value == expected_value) if equals else (actual_value != expected_value)

	def _is_in(self, actual_value, expected_values):
		if not isinstance(expected_values, (list, tuple, set)):
			expected_values = [expected_values]
		if isinstance(actual_value, list):
			return any(v in expected_values for v in actual_value)
		return actual_value in expected_values

	def _compare_numeric(self, actual_value, expected_value, op):
		try:
			actual_num = float(actual_value)
			expected_num = float(expected_value)
		except (TypeError, ValueError):
			return False

		if op == "eq":
			return actual_num == expected_num
		if op == "ne":
			return actual_num != expected_num
		if op == "gt":
			return actual_num > expected_num
		if op == "gte":
			return actual_num >= expected_num
		if op == "lt":
			return actual_num < expected_num
		if op == "lte":
			return actual_num <= expected_num
		return False

	def _check_string_equals(self, cond_dict, request, obj=None):
		for key, expected_value in cond_dict.items():
			actual_value = self._resolve_value(key, request, obj)
			if not self._compare_values(actual_value, expected_value, equals=True):
				return False
		return True

	def _check_string_not_equals(self, cond_dict, request, obj=None):
		for key, expected_value in cond_dict.items():
			actual_value = self._resolve_value(key, request, obj)
			if not self._compare_values(actual_value, expected_value, equals=False):
				return False
		return True

	def _check_string_like(self, cond_dict, request, obj=None):
		for key, expected_value in cond_dict.items():
			actual_value = self._resolve_value(key, request, obj)
			if not self.match_like(actual_value, expected_value):
				return False
		return True

	def _check_string_not_like(self, cond_dict, request, obj=None):
		for key, expected_value in cond_dict.items():
			actual_value = self._resolve_value(key, request, obj)
			if self.match_like(actual_value, expected_value):
				return False
		return True

	def _check_bool(self, cond_dict, request, obj=None):
		for key, expected_bool in cond_dict.items():
			actual_value = self._resolve_value(key, request, obj)
			if bool(actual_value) != bool(expected_bool):
				return False
		return True

	def _check_in(self, cond_dict, request, obj=None):
		for key, expected_values in cond_dict.items():
			actual_value = self._resolve_value(key, request, obj)
			if not self._is_in(actual_value, expected_values):
				return False
		return True

	def _check_not_in(self, cond_dict, request, obj=None):
		for key, expected_values in cond_dict.items():
			actual_value = self._resolve_value(key, request, obj)
			if self._is_in(actual_value, expected_values):
				return False
		return True

	def _check_numeric_equals(self, cond_dict, request, obj=None):
		for key, expected_value in cond_dict.items():
			actual_value = self._resolve_value(key, request, obj)
			if not self._compare_numeric(actual_value, expected_value, "eq"):
				return False
		return True

	def _check_numeric_not_equals(self, cond_dict, request, obj=None):
		for key, expected_value in cond_dict.items():
			actual_value = self._resolve_value(key, request, obj)
			if not self._compare_numeric(actual_value, expected_value, "ne"):
				return False
		return True

	def _check_numeric_greater_than(self, cond_dict, request, obj=None):
		for key, expected_value in cond_dict.items():
			actual_value = self._resolve_value(key, request, obj)
			if not self._compare_numeric(actual_value, expected_value, "gt"):
				return False
		return True

	def _check_numeric_greater_than_equals(self, cond_dict, request, obj=None):
		for key, expected_value in cond_dict.items():
			actual_value = self._resolve_value(key, request, obj)
			if not self._compare_numeric(actual_value, expected_value, "gte"):
				return False
		return True

	def _check_numeric_less_than(self, cond_dict, request, obj=None):
		for key, expected_value in cond_dict.items():
			actual_value = self._resolve_value(key, request, obj)
			if not self._compare_numeric(actual_value, expected_value, "lt"):
				return False
		return True

	def _check_numeric_less_than_equals(self, cond_dict, request, obj=None):
		for key, expected_value in cond_dict.items():
			actual_value = self._resolve_value(key, request, obj)
			if not self._compare_numeric(actual_value, expected_value, "lte"):
				return False
		return True

	def _check_null(self, cond_dict, request, obj=None):
		for key, expected_bool in cond_dict.items():
			actual_value = self._resolve_value(key, request, obj)
			if bool(actual_value is None) != bool(expected_bool):
				return False
		return True


class CustomAccessPolicy(BasePermission):
	"""
	Custom policy checker based on AWS-style policy statements.
	Evaluates user roles and their policy statements to determine access.
	"""

	# Map DRF actions to AWS-style actions
	ACTION_MAP = {
		"list": "view",
		"retrieve": "view",
		"create": "create",
		"update": "change",
		"partial_update": "change",
		"destroy": "delete",
	}

	# Map HTTP methods to AWS-style actions (for APIView)
	METHOD_MAP = {
		"GET": "view",
		"HEAD": "view",
		"OPTIONS": "view",
		"POST": "create",
		"PUT": "change",
		"PATCH": "change",
		"DELETE": "delete",
	}

	def has_permission(self, request, view):
		"""Check if user has permission at view level"""
		return self._has_access(request, view, obj=None)

	def has_object_permission(self, request, view, obj):
		"""Check if user has permission at object level"""
		return self._has_access(request, view, obj=obj)

	def _has_access(self, request, view, obj=None):
		"""Shared access check for view and object level"""
		# Anonymous users denied
		if not request.user or not request.user.is_authenticated:
			return False

		# Superuser allowed
		if request.user.is_superuser:
			return True

		aws_action = self._get_action_name(request, view)
		resource_name = self._get_resource_name(view)
		if not aws_action or not resource_name:
			return False

		# Get user roles
		user_roles = request.user.user_roles.all()
		if not user_roles.exists():
			return False

		evaluator = PolicyConditionEvaluator(self._resolve_value)
		
		# Check policies from all roles
		for user_role in user_roles:
			# Support multiple policies per role (Many-to-Many)
			policies = user_role.role.policies.all()
			if not policies.exists():
				continue

			for role_policy in policies:
				policy = role_policy.policy
				statements = policy.statements or []
				if self._evaluate_statements(statements, aws_action, resource_name, request, evaluator, obj=obj):
					return True

		return False

	def _evaluate_statements(self, statements, aws_action, resource_name, request, evaluator, obj=None):
		"""
		Evaluate AWS-style statements.
		Supports namespace format: resource:action (e.g., customer:view, user:*)
		Returns True if Allow, False if Deny (Deny always wins).
		"""
		allow = False
		deny = False

		for statement in statements:
			effect = statement.get("Effect", "").lower()
			actions = statement.get("Action", [])
			resource = statement.get("Resource", "")

			# Normalize actions to list
			if isinstance(actions, str):
				actions = [actions]

			# Normalize resources to list
			if isinstance(resource, str):
				resource = [resource]

			# Check if action matches (support wildcards and namespaces)
			if not self._match_action(actions, aws_action, resource_name):
				continue

			# Check if resource matches (support wildcards)
			if not evaluator.match_any(resource, resource_name):
				continue

			# Evaluate conditions
			conditions = statement.get("Condition", {})
			if evaluator.evaluate(conditions, request, obj):
				if effect == "allow":
					allow = True
				elif effect == "deny":
					deny = True

		# Deny always takes precedence
		if deny:
			return False

		return allow

	def _match_action(self, patterns, aws_action, resource_name):
		"""
		Match action with namespace support.
		Patterns can be:
		  - "view" (generic)
		  - "customer:view" (namespaced)
		  - "*" (all)
		  - "customer:*" (all for resource)
		"""
		for pattern in patterns:
			if pattern == "*":
				return True
			
			# Check generic action (e.g., "view" matches any resource)
			if pattern == aws_action:
				return True
			
			# Check namespaced action (e.g., "customer:view")
			if ":" in pattern:
				resource_part, action_part = pattern.split(":", 1)
				# Check if resource matches
				if fnmatch(resource_name, resource_part):
					# Check if action matches
					if action_part == "*" or fnmatch(aws_action, action_part):
						return True
		
		return False

	def get_allowed_fields(self, request, view, serializer_fields, obj=None, action=None):
		"""Return allowed fields for current request/action/resource"""
		if not request or not request.user or not request.user.is_authenticated:
			return set()

		if request.user.is_superuser:
			return set(serializer_fields)

		aws_action = action or self._get_action_name(request, view)
		resource_name = self._get_resource_name(view)
		if not aws_action or not resource_name:
			return set()

		all_fields = set(serializer_fields or [])
		if not all_fields:
			return set()

		user_roles = request.user.user_roles.all()
		if not user_roles.exists():
			return set()

		evaluator = PolicyConditionEvaluator(self._resolve_value)
		allow_all = False
		allow_fields = set()
		allow_not_fields = set()
		deny_fields = set()
		deny_not_fields = set()
		deny_all = False

		for user_role in user_roles:
			policies = user_role.role.policies.all()
			if not policies.exists():
				continue

			for role_policy in policies:
				policy = role_policy.policy
				statements = policy.statements or []
				for statement in statements:
					effect = statement.get("Effect", "").lower()
					actions = statement.get("Action", [])
					resource = statement.get("Resource", "")

					if isinstance(actions, str):
						actions = [actions]
					if isinstance(resource, str):
						resource = [resource]

					if not self._match_action(actions, aws_action, resource_name):
						continue
					if not evaluator.match_any(resource, resource_name):
						continue

					conditions = statement.get("Condition", {})
					if not evaluator.evaluate(conditions, request, obj):
						continue

					fields = statement.get("Fields")
					not_fields = statement.get("NotFields")

					if fields is not None and not isinstance(fields, list):
						fields = [fields]
					if not_fields is not None and not isinstance(not_fields, list):
						not_fields = [not_fields]

					field_set = self._expand_field_patterns(fields, all_fields) if fields else set()
					not_field_set = self._expand_field_patterns(not_fields, all_fields) if not_fields else set()

					if effect == "allow":
						if fields:
							allow_fields.update(field_set)
						elif not_fields:
							allow_all = True
							allow_not_fields.update(not_field_set)
						else:
							allow_all = True
					elif effect == "deny":
						if fields:
							deny_fields.update(field_set)
						elif not_fields:
							deny_not_fields.update(not_field_set)
						else:
							deny_all = True

		if deny_all:
			return set()

		if allow_all or allow_not_fields:
			allowed = set(all_fields)
		else:
			allowed = set(allow_fields)

		if allow_not_fields:
			allowed -= allow_not_fields
		if deny_fields:
			allowed -= deny_fields
		if deny_not_fields:
			allowed &= deny_not_fields

		return allowed

	def _expand_field_patterns(self, patterns, all_fields):
		if not patterns:
			return set()
		matched = set()
		for pattern in patterns:
			for field in all_fields:
				if pattern == "*" or fnmatch(field, pattern):
					matched.add(field)
		return matched


	def _resolve_value(self, path, request, obj=None):
		"""
		Resolve path like 'user.role', 'request.is_owner'.
		Returns the actual value.
		"""
		parts = path.split(".")

		if parts[0] == "user":
			# user.role -> get role names of user
			if parts[1] in ["role", "roles"]:
				user_roles = request.user.user_roles.values_list("role__name", flat=True)
				return list(user_roles)
			elif parts[1] == "id":
				return request.user.id
			elif parts[1] == "username":
				return request.user.username
			elif parts[1] == "is_staff":
				return request.user.is_staff
			elif parts[1] == "is_superuser":
				return request.user.is_superuser

		elif parts[0] == "request":
			# request.is_owner -> check if user is owner of object
			if parts[1] == "is_owner" and obj:
				created_by = getattr(obj, "created_by", None)
				return created_by and created_by.id == request.user.id
			elif parts[1] == "is_owner":
				return False
			elif parts[1] == "method":
				return request.method

		elif parts[0] == "obj" and obj:
			# obj.field -> return field value
			attr = parts[1]
			return getattr(obj, attr, None)

		return None

	def _get_action_name(self, request, view):
		"""Resolve action name from view or HTTP method"""
		action = getattr(view, "action", None)
		if action:
			return self.ACTION_MAP.get(action, action)
		return self.METHOD_MAP.get(request.method)

	def _get_resource_name(self, view):
		"""Resolve resource name from view/queryset/serializer"""
		resource_name = getattr(view, "resource_name", None)
		if resource_name:
			return resource_name

		queryset = getattr(view, "queryset", None)
		if queryset is not None:
			model = getattr(queryset, "model", None)
			if model:
				return model._meta.model_name

		# Try get_queryset() if available
		get_queryset = getattr(view, "get_queryset", None)
		if callable(get_queryset):
			try:
				model = get_queryset().model
				return model._meta.model_name
			except Exception:
				pass

		serializer_class = getattr(view, "serializer_class", None)
		if serializer_class is not None:
			model = getattr(getattr(serializer_class, "Meta", None), "model", None)
			if model:
				return model._meta.model_name

		return None

