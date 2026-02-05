# Hướng dẫn thiết kế phân quyền CRUD theo kiểu AWS Policy (DRF + drf-access-policy)

Tài liệu này mô tả cách thiết kế phân quyền trả lời câu hỏi: **Ai**, **có quyền gì**, **ở resource nào**, **với điều kiện là gì** theo phong cách AWS policy, sử dụng **DRF** và **drf-access-policy**.

---

## Mục tiêu chính
1. **User - Role: Many-to-Many** – Mỗi user có thể có nhiều role, mỗi role có nhiều user
2. **Role Management API** – CRUD role, policy để người dùng có thể custom role và statements
3. **Policy theo AWS Style** – Lưu statements dạng JSON trong DB, có thể thay đổi runtime
4. **CRUD Customer có phân quyền** – Dựa trên role + policy của user

---

## 1) Cài đặt thư viện
Cài thêm package (nếu chưa có):
```bash
pip install drf-access-policy
```

---

## 2) Cấu trúc Database - Models

### 2.1 Mối quan hệ User ↔ Role (Many-to-Many)
```
User (Django built-in)
  ↓ (ManyToMany via UserRole)
  Role
    ↓ (OneToOne)
    Policy (chứa statements JSON)
```

**Chi tiết:**
- **User** (Django): Người dùng hệ thống
- **Role**: Tên role (admin, staff, owner, v.v.)
  - Field: `name` (unique), `description`, `created_at`, `updated_at`
- **Policy**: Lưu AWS-style statements cho mỗi role
  - Field: `role` (OneToOne), `statements` (JSONField), `created_at`, `updated_at`
- **UserRole**: Junction table quản lý mối quan hệ (có thể gán/bỏ role động)
  - Field: `user` (FK), `role` (FK), `assigned_at`
- **Customer**: Resource CRUD
  - Field: `full_name`, `email`, `phone`, `address`, `created_by` (FK→User), `created_at`, `updated_at`

### 2.2 Permission (Django Auth)
Tại `Customer` model, khai báo permissions để Django tự tạo record trong `auth_permission`:
- `view_customer` – xem danh sách/chi tiết
- `add_customer` – tạo mới
- `change_customer` – cập nhật
- `delete_customer` – xóa

Mục đích: có danh sách quyền chuẩn, sau đó map vào `Action` của AWS policy.

---

## 3) Mapping Action theo AWS style

### 3.1 DRF Action → AWS Action → Django Permission
```
DRF Action           AWS Action    Django Permission
─────────────────────────────────────────────────
list, retrieve   →   view      →   view_customer
create           →   create    →   add_customer
update, patch    →   change    →   change_customer
destroy          →   delete    →   delete_customer
```

### 3.2 Policy Statement sử dụng AWS Action
```json
{
  "Version": "1.0",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["view", "create"],
      "Resource": "customer",
      "Condition": {
        "StringEquals": {"user.role": "admin"}
      }
    },
    {
      "Effect": "Deny",
      "Action": ["delete"],
      "Resource": "customer",
      "Condition": {
        "StringEquals": {"user.role": "staff"}
      }
    }
  ]
}
```

---

## 4) API Endpoints - CRUD Role & Policy (Cho phép tùy chỉnh)

### 4.1 Role Management
```
GET    /api/roles/              – Liệt kê tất cả role
POST   /api/roles/              – Tạo role mới
GET    /api/roles/{id}/         – Chi tiết role (kèm policy)
PUT    /api/roles/{id}/         – Cập nhật role
DELETE /api/roles/{id}/         – Xóa role
```

### 4.2 Policy Management
```
GET    /api/policies/           – Liệt kê policy
POST   /api/policies/           – Tạo policy mới (gán cho role)
GET    /api/policies/{id}/      – Chi tiết policy + statements
PUT    /api/policies/{id}/      – Cập nhật statements (quan trọng!)
DELETE /api/policies/{id}/      – Xóa policy
```

**Quan trọng:** PUT `/api/policies/{id}/` cho phép người dùng cập nhật statements → thay đổi quyền runtime.

### 4.3 User Role Assignment (ManyToMany)
```
GET    /api/user-roles/                 – Liệt kê user-role mapping
GET    /api/user-roles/?user_id=123     – Xem role của user nào đó
POST   /api/user-roles/                 – Gán role cho user
DELETE /api/user-roles/{id}/            – Bỏ role khỏi user
```

### 4.4 Customer Management (có phân quyền)
```
GET    /api/customers/          – Liệt kê customer (filter theo quyền)
POST   /api/customers/          – Tạo customer (ghi nhận created_by)
GET    /api/customers/{id}/     – Chi tiết customer
PUT    /api/customers/{id}/     – Cập nhật customer
DELETE /api/customers/{id}/     – Xóa customer
```

---

## 5) Thiết kế Policy Class (drf-access-policy)

### 5.1 Cơ chế hoạt động
1. User gửi request tới endpoint (vd: POST /api/customers/)
2. DRF gọi `permission_classes` (trong ViewSet)
3. Policy class kiểm tra:
   - Lấy `action` hiện tại (list, create, retrieve, update, destroy)
   - Lấy danh sách role của user
   - Duyệt policy statements của từng role
   - Match `Action`, `Resource`, `Condition`
   - Quyết định Allow / Deny

### 5.2 Ví dụ Policy Structure (JSON)
```json
{
  "Version": "1.0",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["view", "create", "change", "delete"],
      "Resource": "customer",
      "Condition": {
        "StringEquals": {"user.role": "admin"}
      }
    },
    {
      "Effect": "Allow",
      "Action": ["view", "change"],
      "Resource": "customer",
      "Condition": {
        "Bool": {"request.is_owner": true}
      }
    },
    {
      "Effect": "Deny",
      "Action": ["delete"],
      "Resource": "customer",
      "Condition": {
        "StringEquals": {"user.role": "staff"}
      }
    }
  ]
}
```

### 5.3 Condition Evaluators
Các loại condition cần code evaluate:
- **StringEquals** – So sánh string, vd: `user.role == "admin"`
- **Bool** – Kiểm tra condition bool, vd: `request.is_owner` (tính từ `obj.created_by_id == request.user.id`)
- Có thể mở rộng thêm condition type khác (DateAfter, StringLike, v.v.)

---

## 6) Flow xử lý Permission

```
Request từ user
    ↓
DRF ViewSet (CustomerViewSet) có permission_classes = [CustomAccessPolicy]
    ↓
CustomAccessPolicy.has_permission() được gọi
    ↓
  1. Lấy action (list, create, retrieve, update, destroy)
  2. Lấy user roles từ UserRole table
  3. Duyệt statements của từng role
    ↓
  3a. Match Action với statement.Action?
  3b. Match Resource với statement.Resource?
  3c. Evaluate Condition (StringEquals, Bool, etc.)
    ↓
  4. Nếu Effect=Allow → return True
  5. Nếu Effect=Deny → return False
    ↓
Response (200 OK hoặc 403 Forbidden)
```

---

## 7) Checklist Triển khai

- [ ] **Models**: Khai báo Role, Policy, UserRole, cập nhật Customer
- [ ] **Permissions**: Thêm permissions trong Customer.Meta.permissions
- [ ] **Migrations**: `makemigrations` + `migrate` để tạo bảng
- [ ] **Serializers**: RoleSerializer, PolicySerializer, UserRoleSerializer
- [ ] **ViewSets**: RoleViewSet, PolicyViewSet, UserRoleViewSet, CustomerViewSet
- [ ] **URLs**: Thêm routes cho role, policy, user-role
- [ ] **CustomAccessPolicy**: Implement policy class để kiểm tra quyền
- [ ] **Gắn Policy**: Thêm `permission_classes = [CustomAccessPolicy]` vào CustomerViewSet
- [ ] **Test**: Tạo role + policy, gán user-role, test CRUD customer qua API/Swagger

---

## 8) Ví dụ: Tạo Role + Policy qua API

### 8.1 Tạo role "Admin"
```bash
POST /api/roles/
Content-Type: application/json

{
  "name": "admin",
  "description": "Administrator with full access"
}
# Response: {id: 1, name: "admin", ...}
```

### 8.2 Tạo policy cho role "Admin"
```bash
POST /api/policies/
Content-Type: application/json

{
  "role": 1,
  "statements": [
    {
      "Effect": "Allow",
      "Action": ["view", "create", "change", "delete"],
      "Resource": "customer",
      "Condition": {
        "StringEquals": {"user.role": "admin"}
      }
    }
  ]
}
```

### 8.3 Gán role "Admin" cho user "john"
```bash
POST /api/user-roles/
Content-Type: application/json

{
  "role_id": 1
}
# Ghi nhận: john (request.user) được gán role admin
```

### 8.4 Giờ user "john" có quyền CRUD customer
```bash
GET /api/customers/          # ✓ Allowed (view)
POST /api/customers/         # ✓ Allowed (create)
PUT /api/customers/1/        # ✓ Allowed (change)
DELETE /api/customers/1/     # ✓ Allowed (delete)
```

---

## 9) Gợi ý mở rộng

1. **Audit Logging** – Ghi lại ai thay đổi role/policy khi nào
2. **Policy Versioning** – Giữ lịch sử statement thay đổi
3. **Batch Assignment** – Gán role cho nhiều user cùng lúc
4. **Policy Template** – Có template role sẵn (admin, staff, viewer)
5. **Cache Policy** – Cache statements để giảm DB query
6. **Policy Conflict Resolution** – Xử lý khi user có nhiều role với quyền xung đột

---

## 10) Kết luận

Cấu trúc này cho phép:
- **Dynamic**: Tạo/sửa/xóa role + policy runtime qua API
- **AWS-style**: Policy statements rõ ràng, dễ đọc, dễ mở rộng
- **Flexible**: Điều kiện (Condition) có thể custom
- **Scalable**: User có nhiều role, role có nhiều statement

Khi bạn cần thay đổi quyền, chỉ cần gọi API cập nhật policy statements – không cần redeploy code!
