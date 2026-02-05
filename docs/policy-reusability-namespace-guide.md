# Policy Reusability & Namespace - Usage Guide

## Cải Thiện 1: Policy Reusability

### Trước (OneToOne)
```
Role1 → Policy1 (1 policy)
Role2 → Policy2 (1 policy, copy of Policy1)
Role3 → Policy3 (1 policy, copy of Policy1)
```
❌ Trùng lặp code, khó maintain

### Sau (Many-to-Many)
```
Policy1 (Read-only access) →  Role1, Role2, Role3
Policy2 (Admin access)    →  Role4
Policy3 (Developer access) → Role5, Role6
```
✅ Policy reusable, dễ maintain, quản lý tập trung

---

## Cách Dùng

### 1. Tạo Policy (standalone, reusable)
```bash
POST /api/policies/
{
  "name": "ReadOnlyPolicy",
  "description": "Chỉ xem, không sửa/xóa",
  "statements": [
    {
      "Effect": "Allow",
      "Action": ["customer:view", "user:view"],
      "Resource": "*"
    }
  ]
}
```

### 2. Tạo Role
```bash
POST /api/roles/
{
  "name": "viewer",
  "description": "Người xem"
}
```

### 3. Attach Policy vào Role (Many-to-Many)
```bash
POST /api/role-policies/
{
  "role_id": 1,
  "policy_id": 1
}
```

Giờ bạn có thể attach thêm policy khác cho cùng role:
```bash
POST /api/role-policies/
{
  "role_id": 1,
  "policy_id": 2   # Policy khác
}
```

### 4. Assign Role cho User
```bash
POST /api/user-roles/
{
  "user": 1,
  "role_id": 1  # Role có nhiều policy
}
```

---

## Ưu Điểm

| Trước | Sau |
|-------|-----|
| 1 role = 1 policy | 1 role = nhiều policy |
| Copy policy để reuse | Share 1 policy cho nhiều role |
| Sửa 1 policy → sửa nhiều nơi | Sửa 1 policy → tất cả role update |
| Khó quản lý | Dễ quản lý tập trung |

---

## Cải Thiện 2: Resource Namespace

### Trước (Generic)
```json
{
  "Action": ["view", "create"],
  "Resource": "customer"
}
```
❌ Không clear resource, khó mở rộng

### Sau (Namespaced)
```json
{
  "Action": ["customer:view", "customer:create", "user:*"],
  "Resource": "*"
}
```
✅ Clear, explicit, dễ mở rộng

---

## Format Namespace

```
resource:action
```

### Ví dụ
```json
{
  "Action": [
    "customer:view",        // Xem customer
    "customer:create",      // Tạo customer
    "customer:change",      // Sửa customer
    "customer:delete",      // Xóa customer
    "customer:*",           // Tất cả action customer
    "user:view",            // Xem user
    "user:*",               // Tất cả action user
    "role:*",               // Tất cả action role
    "*:*",                  // Tất cả action tất cả resource
    "*"                     // Backward compatible - generic allow
  ]
}
```

---

## Policy Examples - Sau Cải Thiện

### Example 1: Admin - Full Control
```json
[
  {
    "Effect": "Allow",
    "Action": "*",
    "Resource": "*"
  }
]
```

### Example 2: Viewer - Read Only
```json
[
  {
    "Effect": "Allow",
    "Action": ["customer:view", "user:view"],
    "Resource": "*"
  }
]
```

### Example 3: Sales - View All, Manage Own
```json
[
  {
    "Effect": "Allow",
    "Action": "customer:view",
    "Resource": "*"
  },
  {
    "Effect": "Allow",
    "Action": ["customer:create", "customer:change", "customer:delete"],
    "Resource": "*",
    "Condition": {
      "Bool": {
        "request.is_owner": true
      }
    }
  }
]
```

### Example 4: Manager - All Customer + View User
```json
[
  {
    "Effect": "Allow",
    "Action": "customer:*",
    "Resource": "*"
  },
  {
    "Effect": "Allow",
    "Action": "user:view",
    "Resource": "*"
  }
]
```

### Example 5: Intern - Create Only (No Delete)
```json
[
  {
    "Effect": "Allow",
    "Action": ["customer:view", "customer:create"],
    "Resource": "*"
  },
  {
    "Effect": "Deny",
    "Action": "customer:delete",
    "Resource": "*"
  }
]
```

### Example 6: Dev - Service:Action style
```json
[
  {
    "Effect": "Allow",
    "Action": "role:*",
    "Resource": "*"
  },
  {
    "Effect": "Allow",
    "Action": "policy:view",
    "Resource": "*"
  }
]
```

---

## Backward Compatibility

Hệ thống vẫn hỗ trợ format cũ (generic):

```json
{
  "Action": ["view", "create"],
  "Resource": "customer"
}
```

Sẽ match với:
- `customer:view` ✓
- `customer:create` ✓
- `user:view` ✗ (resource khác)

---

## Wildcard Matching

### Exact Match
```json
"Action": ["customer:view"]    // Chỉ customer:view
```

### Wildcard Resource
```json
"Action": ["*:view"]           // view action cho tất cả resource
```

### Wildcard Action
```json
"Action": ["customer:*"]       // Tất cả action customer
```

### Wildcard Both
```json
"Action": ["*:*", "*"]         // Everything
```

### Pattern Match
```json
"Action": ["customer*:view"]   // customerXXX:view
"Action": ["*order:create"]    // XXXorder:create
```

---

## API Usage

### Get Role với tất cả Policy
```bash
GET /api/roles/1/
```

Response:
```json
{
  "id": 1,
  "name": "viewer",
  "description": "Viewer role",
  "policies": [
    {
      "id": 1,
      "policy": 1,
      "policy_detail": {
        "id": 1,
        "name": "ReadOnlyPolicy",
        "statements": [...]
      },
      "assigned_at": "2024-01-01T10:00:00Z"
    }
  ]
}
```

### List Role-Policy Mapping
```bash
GET /api/role-policies/?role_id=1
```

### Attach/Detach Policy
```bash
# Attach
POST /api/role-policies/
{ "role_id": 1, "policy_id": 2 }

# Detach
DELETE /api/role-policies/1/
```

---

## Migration từ Cũ sang Mới

Nếu bạn có data cũ (1 role = 1 policy):

```python
# Script migration
from core.models import Role, Policy, RolePolicy

for role in Role.objects.all():
    # Lấy policy cũ từ role.policy (OneToOne)
    if hasattr(role, 'policy'):
        policy = role.policy
        # Tạo RolePolicy mới
        RolePolicy.objects.create(role=role, policy=policy)
```

---

## Best Practices

### 1. Policy Naming
```
ReadOnlyPolicy
AdminPolicy
SalesPolicy
DeveloperPolicy
InternPolicy
```

### 2. Namespace Convention
```
resource:action
customer:view
customer:create
user:manage
role:admin
policy:audit
```

### 3. Reuse Policy
```
✓ 1 Policy cho nhiều Role (Many-to-Many)
✓ Share logic giữa role
✓ Dễ maintain
```

### 4. Override dengan Deny
```json
[
  { "Effect": "Allow", "Action": "customer:*" },
  { "Effect": "Deny", "Action": "customer:delete" }
]
```

---

## Troubleshooting

**Q: Policy không apply?**
A: Kiểm tra role attachment:
```bash
GET /api/role-policies/?role_id=YOUR_ROLE_ID
```

**Q: Action namespace không match?**
A: Kiểm tra format: `resource:action` (với dấu `:`)

**Q: Wildcard không match?**
A: Dùng `*` thay vì `%` hoặc `?`

---

## Summary

Sau cải thiện:
- ✅ Policy reusable (Many-to-Many)
- ✅ Resource namespace clear (customer:view)
- ✅ Dễ maintain & scale
- ✅ Backward compatible
- ✅ AWS-like convention
