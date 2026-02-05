# DRF + AWS-Style Access Policy Implementation

Sample project triển khai phân quyền CRUD customer sử dụng Django REST Framework + drf-access-policy theo kiểu AWS Policy.

## Cấu trúc

### Models
- **User**: Django built-in user model
- **Role**: Tên role (admin, staff, v.v.)
- **Policy**: AWS-style statements cho mỗi role
- **UserRole**: Many-to-Many relationship giữa User và Role
- **Customer**: Resource CRUD

### Cơ chế phân quyền
1. User được gán 1 hoặc nhiều role
2. Mỗi role có 1 policy (JSON statements)
3. Khi user gọi API, CustomAccessPolicy kiểm tra:
   - Lấy role của user
   - Duyệt statements của role
   - Match action, resource, condition
   - Quyết định Allow/Deny

## Setup & Run

### 1. Cài đặt dependencies
```bash
pip install -r requirements.txt
```

### 2. Tạo migrations và database
```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Tạo sample data (roles, users, policies)
```bash
python run_setup.py
```

### 4. Chạy server
```bash
python manage.py runserver
```

Server chạy tại: http://127.0.0.1:8000

### 5. Truy cập Swagger UI
```
http://127.0.0.1:8000/api/docs/
```

## Test Credentials

Sau khi chạy `python run_setup.py`:

```
Admin user:
  Username: admin
  Password: admin123
  Roles: admin
  Quyền: view, create, change, delete customer

Staff user:
  Username: staff_user
  Password: staff123
  Roles: staff
  Quyền: view, create, change customer (NO delete)
```

## API Endpoints

### Authentication
- **POST** `/api/token/` - Lấy JWT access token
- **POST** `/api/token/refresh/` - Refresh token

### Role Management
- **GET** `/api/roles/` - Liệt kê role
- **POST** `/api/roles/` - Tạo role mới
- **GET** `/api/roles/{id}/` - Chi tiết role (kèm policy)
- **PUT** `/api/roles/{id}/` - Cập nhật role
- **DELETE** `/api/roles/{id}/` - Xóa role

### Policy Management
- **GET** `/api/policies/` - Liệt kê policy
- **POST** `/api/policies/` - Tạo policy mới
- **GET** `/api/policies/{id}/` - Chi tiết policy + statements
- **PUT** `/api/policies/{id}/` - **Cập nhật statements (QUAN TRỌNG!)**
- **DELETE** `/api/policies/{id}/` - Xóa policy

### User Role Assignment
- **GET** `/api/user-roles/` - Liệt kê user-role mapping
- **GET** `/api/user-roles/?user_id=123` - Xem role của user
- **POST** `/api/user-roles/` - Gán role cho user
- **DELETE** `/api/user-roles/{id}/` - Bỏ role khỏi user

### User Management (APIView-based)
- **GET** `/api/users/` - Liệt kê tất cả users (có quyền view user)
- **POST** `/api/users/` - Tạo user mới (có quyền create user)
- **GET** `/api/users/{id}/` - Chi tiết user (kèm role)
- **PUT** `/api/users/{id}/` - Cập nhật user đầy đủ
- **PATCH** `/api/users/{id}/` - Cập nhật user từng phần
- **DELETE** `/api/users/{id}/` - Xóa user (có quyền delete user)

### Customer Management
- **GET** `/api/customers/` - Liệt kê customer (có filter theo quyền)
- **POST** `/api/customers/` - Tạo customer (lưu created_by tự động)
- **GET** `/api/customers/{id}/` - Chi tiết customer
- **PUT** `/api/customers/{id}/` - Cập nhật customer
- **DELETE** `/api/customers/{id}/` - Xóa customer

## Cách Test qua Swagger UI

### 1. Đăng nhập lấy token
1. Mở http://127.0.0.1:8000/api/docs/
2. Tìm endpoint **POST /api/token/**
3. Nhập:
   ```json
   {
     "username": "admin",
     "password": "admin123"
   }
   ```
4. Copy **access token** từ response

### 2. Gắn token vào header
1. Click **Authorize** button (góc trên cùng Swagger UI)
2. Nhập: `Bearer <access_token>`
3. Click **Authorize**

### 3. Test CRUD Customer
1. Thử **GET /api/customers/** → Should return 200 (admin có quyền view)
2. Thử **POST /api/customers/** với body:
   ```json
   {
     "full_name": "John Doe",
     "email": "john@example.com",
     "phone": "0123456789",
     "address": "123 Main St"
   }
   ```
   → Should return 201 (admin có quyền create)

3. Thử **DELETE /api/customers/1/** 
   → Should return 204 (admin có quyền delete)

### 4. Test với staff user
1. Đăng nhập với `staff_user / staff123`
2. Lấy access token
3. Gắn vào header
4. Test DELETE → Should return **403 Forbidden** (staff không có quyền delete)
5. Test GET/POST/PUT → Should return 200 (staff có quyền)

## Policy Statements Format

AWS-style policy statements lưu trong `Policy.statements`:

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
      "Action": ["view", "create", "change", "delete"],
      "Resource": "user",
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
      "Resource": "customer"
    }
  ]
}
```

### Supported Resources
- **customer** - Customer CRUD operations
- **user** - User CRUD operations
- ***** - All resources (wildcard)

### Supported Condition Types
- **StringEquals**: So sánh string
  - `"user.role": "admin"` – Check role name
- **Bool**: Kiểm tra điều kiện bool
  - `"request.is_owner": true` – Check nếu user là người tạo object

Có thể extend thêm condition type khác (DateAfter, StringLike, v.v.) trong `CustomAccessPolicy._evaluate_conditions()`.

## Cấu trúc Code

```
core/                      # Access control system (reusable)
├── models.py              # Role, Policy, UserRole
├── serializers.py         # Serializers for Role/Policy/UserRole/User
├── views.py               # ViewSets + APIViews for CRUD
├── permissions.py         # CustomAccessPolicy + UserAccessPolicy
├── urls.py                # API routes (roles, policies, user-roles, users)
├── admin.py               # Django admin config
└── migrations/            # Database migrations

customers/                 # Business logic (customer management)
├── models.py              # Customer model
├── serializers.py         # CustomerSerializer
├── views.py               # CustomerViewSet with CustomAccessPolicy
├── urls.py                # Customer routes
├── admin.py               # Customer admin config
└── migrations/            # Customer migrations

config/
├── settings.py            # DRF + drf-spectacular config
├── urls.py                # Main URLs + Swagger
└── ...

run_setup.py              # Script để tạo sample data
manage.py                 # Django management
db.sqlite3                # Database
```

## Key Features

✅ **Dynamic Role Management** – CRUD role qua API  
✅ **Dynamic Policy Update** – Sửa statements runtime  
✅ **AWS-Style Statements** – Rõ ràng, dễ đọc  
✅ **Condition Evaluation** – Support StringEquals, Bool  
✅ **Many-to-Many User-Role** – 1 user nhiều role  
✅ **Django Admin** – Manage roles, policies, user-roles  
✅ **Swagger UI** – Test API nhanh chóng  
✅ **JWT Authentication** – Secure token-based auth  

## Mở rộng trong tương lai

1. **Audit Logging** – Ghi lại thay đổi role/policy
2. **Policy Versioning** – Giữ lịch sử statement
3. **Policy Template** – Template sẵn (admin, staff, viewer)
4. **Cache Policy** – Cache để giảm DB query
5. **Policy Conflict Resolution** – Xử lý conflict khi user nhiều role
6. **Support more resources** – Extend từ "customer" sang resource khác
7. **Attribute-based access** – Field-level permission

## Tài liệu tham khảo

- [docs/access-policy.md](docs/access-policy.md) – Chi tiết thiết kế
- [Django REST Framework](https://www.django-rest-framework.org/)
- [drf-spectacular](https://drf-spectacular.readthedocs.io/)
- [AWS IAM Policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html)
