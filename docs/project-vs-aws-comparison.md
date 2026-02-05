# So Sánh Cấu Trúc IAM - Project vs AWS

## Cấu Trúc Hiện Tại - Project

```
User (Django User)
  ├── id, username, email, password, first_name, last_name
  ├── is_staff, is_superuser, is_active
  └── user_roles (ForeignKey) → UserRole

UserRole (ManyToMany)
  ├── user_id (FK → User)
  ├── role_id (FK → Role)
  └── assigned_at

Role
  ├── id, name, description
  ├── created_at, updated_at
  └── policy (OneToOne) → Policy

Policy
  ├── id, role_id (OneToOne)
  ├── statements (JSONField - AWS-style statements)
  ├── created_at, updated_at
  └── [
      {
        "Effect": "Allow/Deny",
        "Action": ["view", "create", "change", "delete"],
        "Resource": ["customer", "user", "*"],
        "Condition": {...}
      }
    ]
```

---

## Cấu Trúc AWS IAM

```
AWS Account
  └── Principal (User/Role/Group)
      ├── IAM User
      │   ├── Name, ARN
      │   ├── Access Keys (for API)
      │   ├── Attached Policies (inline or managed)
      │   └── Groups (membership)
      │
      ├── IAM Role
      │   ├── Name, ARN
      │   ├── Trust Relationship (who can assume)
      │   ├── Attached Policies (inline or managed)
      │   └── Assume Role Policy
      │
      └── IAM Group
          ├── Name
          ├── Attached Policies
          └── Members (Users)

IAM Policy
  ├── Managed Policy (standalone, reusable)
  │   ├── Name, ARN, Version
  │   └── Policy Document (statements)
  │
  └── Inline Policy (attached to single entity)
      ├── No separate identity
      └── Deleted with entity

Policy Document
  └── [
      {
        "Effect": "Allow/Deny",
        "Principal": {"AWS": "arn:aws:iam::ACCOUNT:user/NAME"},
        "Action": ["s3:GetObject", "ec2:DescribeInstances"],
        "Resource": ["arn:aws:s3:::bucket/*"],
        "Condition": {...}
      }
    ]
```

---

## Bảng So Sánh Chi Tiết

| Khía Cạnh | Project | AWS | Ghi Chú |
|-----------|---------|-----|--------|
| **User Model** | Django User + UserRole | IAM User | Project dùng Django User, AWS dùng IAM User |
| **Role Model** | Role (custom) | IAM Role | Project có Role riêng, AWS có Role + User khác nhau |
| **Policy** | OneToOne (1 role = 1 policy) | Many-to-Many (1 policy → nhiều entity) | AWS policy reusable, Project chưa |
| **Assign Policy** | Role → Policy | User/Role/Group → Policies | Project simpler, AWS more flexible |
| **Multi-role** | User có nhiều Role ✓ | User/Role/Group ✓ | Cả 2 đều support |
| **Trust Relationship** | Không có | Có (AssumeRole) | AWS có, Project không |
| **Inline vs Managed** | Chỉ inline | Cả 2 | AWS support both |
| **Principal** | Không explicit | Explicit ARN format | AWS ARN rõ ràng, Project implicit |
| **Action Format** | String ("view", "create") | Service:Action ("s3:GetObject") | AWS dùng namespace |
| **Resource Format** | String ("customer") | ARN ("arn:aws:s3:::bucket/*") | AWS ARN, Project simple |
| **Condition** | Support (14 operators) | Support (AWS condition operators) | Similar nhưng operator khác |
| **Effect** | Allow/Deny | Allow/Deny | Giống |
| **Deny Priority** | Deny > Allow | Deny > Allow | Giống |

---

## Chi Tiết So Sánh

### 1. User vs Principal

**Project:**
```python
User (Django User)
  - is_superuser → Bypass quyền
  - user_roles → Get roles
```

**AWS:**
```
IAM User
  - Can assume IAM Role
  - Can have inline/managed policies
  - Has access keys
  
IAM Role
  - Can be assumed by User/Service
  - Has trust relationship
  - Has policies
```

**Khác biệt:**
- Project: User có role trực tiếp
- AWS: User assume Role (AssumeRole policy)

---

### 2. Role Model

**Project:**
```python
class Role(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    policy = models.OneToOneField(Policy)
```

**AWS:**
```
IAM Role
  - Name
  - Description
  - Trust Relationship (AssumeRolePolicyDocument)
  - Attached Policies (multiple)
  - Inline Policies (multiple)
  - ARN: arn:aws:iam::ACCOUNT:role/ROLE-NAME
```

**Khác biệt:**
- Project: 1 Role = 1 Policy (OneToOne)
- AWS: 1 Role có thể attach nhiều Policy

---

### 3. Policy Reusability

**Project:**
```python
# 1 policy gắn 1 role (OneToOne)
policy = Policy(role=admin_role)
policy.save()

# Nếu muốn reuse policy, phải copy toàn bộ
```

**AWS:**
```
# Managed Policy - Reusable
CreateManagedPolicy("ReadOnlyAccess")
  → AttachUserPolicy(user1, "ReadOnlyAccess")
  → AttachUserPolicy(user2, "ReadOnlyAccess")
  → AttachRolePolicy(role1, "ReadOnlyAccess")

# Inline Policy - Only 1 entity
CreateInlinePolicy(user1, "UpdateProfile")
```

**Khác biệt:**
- Project: Mỗi role có policy riêng (OneToOne)
- AWS: Policy standalone, nhiều entity share (Managed Policy)

---

### 4. Action Format

**Project:**
```json
{
  "Action": ["view", "create", "change", "delete"]
}
```

**AWS:**
```json
{
  "Action": [
    "s3:GetObject",
    "s3:PutObject",
    "ec2:DescribeInstances",
    "iam:GetUser",
    "*"
  ]
}
```

**Khác biệt:**
- Project: Generic action (view, create, change, delete)
- AWS: Service:Action (service:action)
- AWS: Hỗ trợ wildcard (s3:*, ec2:Describe*)

---

### 5. Resource Format

**Project:**
```json
{
  "Resource": ["customer", "user", "role", "*"]
}
```

**AWS:**
```json
{
  "Resource": [
    "arn:aws:s3:::my-bucket",
    "arn:aws:s3:::my-bucket/*",
    "arn:aws:ec2:us-east-1:123456789:instance/*",
    "*"
  ]
}
```

**Khác biệt:**
- Project: Simple string (model name)
- AWS: ARN (Amazon Resource Name) - globally unique
- AWS: Include region, account, resource-id

---

### 6. Condition Support

**Project:**
```json
{
  "Condition": {
    "StringEquals": {"user.roles": "admin"},
    "Bool": {"request.is_owner": true},
    "NumericGreaterThan": {"user.id": 10},
    "And": [...],
    "Or": [...]
  }
}
```

**AWS:**
```json
{
  "Condition": {
    "StringEquals": {"aws:username": "johndoe"},
    "StringLike": {"s3:prefix": ["home/${aws:username}/*"]},
    "IpAddress": {"aws:SourceIp": "192.0.2.0/24"},
    "DateGreaterThan": {"aws:CurrentTime": "2024-01-01T00:00:00Z"},
    "Bool": {"aws:MultiFactorAuthPresent": true}
  }
}
```

**Khác biệt:**
- Project: Object attributes (user.roles, request.is_owner)
- AWS: AWS condition keys (aws:username, aws:SourceIp, aws:CurrentTime)
- AWS: Hỗ trợ IP, Date, Tag, VPC, v.v.

---

### 7. Trust Relationship (AssumeRole)

**Project:**
```python
# User trực tiếp có Role
user_role = UserRole(user=user, role=admin_role)
user_role.save()
# User có quyền ngay
```

**AWS:**
```json
# Trust Relationship (AssumeRole Policy)
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "ec2.amazonaws.com",
        "AWS": "arn:aws:iam::ACCOUNT:user/NAME"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}

# User phải "assume" role trước khi có quyền
```

**Khác biệt:**
- Project: Direct assignment
- AWS: Explicit trust + assume action

---

### 8. Inline vs Managed Policy

**Project:**
```python
# Chỉ inline (gắn trong Role)
policy = Policy(
    role=admin_role,
    statements=[...]
)
```

**AWS:**
```
Managed Policy (Standalone)
  - Có tên, version, ARN riêng
  - Có thể attach 10 policy cho 1 user
  - Reusable

Inline Policy (Attached)
  - Gắn vào 1 entity
  - Không reusable
  - Xóa entity → xóa policy
```

---

### 9. Access Keys

**Project:**
```python
# Dùng Django Token
user.auth_token
```

**AWS:**
```
IAM User
  - Access Key ID
  - Secret Access Key
  - (Credentials cho programmatic access)
```

**Khác biệt:**
- Project: Token-based (DRF)
- AWS: Key-based (Access Key + Secret)

---

### 10. Principal Field

**Project:**
```json
// Implicit - từ request.user
{
  "Effect": "Allow",
  "Action": "view",
  "Resource": "customer"
  // Ai? → request.user
}
```

**AWS:**
```json
{
  "Effect": "Allow",
  "Principal": {
    "AWS": "arn:aws:iam::123456789:user/johndoe",
    "Service": "lambda.amazonaws.com"
  },
  "Action": "sts:AssumeRole"
}
```

**Khác biệt:**
- Project: Principal implicit (từ context)
- AWS: Principal explicit (ARN format)

---

## Ưu Điểm & Nhược Điểm

### Project
**Ưu:**
- ✓ Đơn giản, dễ hiểu
- ✓ Gọn (1 role = 1 policy)
- ✓ Đủ cho app level permission
- ✓ Condition flexible (support And/Or)

**Nhược:**
- ✗ Policy không reusable (OneToOne)
- ✗ Không có managed policy
- ✗ Không có trust relationship
- ✗ Action/Resource format quá generic
- ✗ Condition keys limited (không có IP, Date, v.v.)

### AWS
**Ưu:**
- ✓ Policy reusable (managed)
- ✓ Fine-grained (service:action)
- ✓ Condition keys rich (IP, Date, Tag, v.v.)
- ✓ Trust relationship flexible
- ✓ Denying & allowing explicit
- ✓ Service integration (EC2, Lambda, S3, v.v.)

**Nhược:**
- ✗ Phức tạp, learning curve cao
- ✗ ARN format dài dòng
- ✗ Managed policy vs inline confusing

---

## Cải Thiện Gợi Ý

### 1. Policy Reusability (Many-to-Many)
```python
class Policy(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    statements = models.JSONField()

class RolePolicy(models.Model):
    role = models.ForeignKey(Role, related_name='policies')
    policy = models.ForeignKey(Policy)
    # 1 role → nhiều policy
```

### 2. Action/Resource Namespace
```json
{
  "Action": ["customer:view", "customer:create", "user:*"],
  "Resource": ["customer/*", "user/*/profile"]
}
```

### 3. Thêm Condition Keys
```json
{
  "Condition": {
    "IpAddress": {"request.ip": "192.168.1.0/24"},
    "DateGreaterThan": {"request.time": "2024-12-01"}
  }
}
```

### 4. Principal Explicit
```json
{
  "Principal": {
    "User": 123,
    "Role": "admin"
  }
}
```

---

## Kết Luận

| Tiêu Chí | Project | AWS |
|----------|---------|-----|
| **Độ phức tạp** | Simple | Complex |
| **Sử dụng** | Small-mid app | Enterprise |
| **Policy reuse** | Không | Có |
| **Condition** | Basic | Advanced |
| **Permission model** | RBAC + ABAC | RBAC + ABAC + Resource-based |

**Project phù hợp cho:**
- Single application
- Internal use
- Không cần policy share
- Không cần complex condition

**Để gần với AWS:**
- Thêm policy reusability (Many-to-Many)
- Thêm namespace trong Action/Resource
- Thêm IP/Date conditions
- Thêm principal explicit
