# Flow CRUD Customer - Policy Examples

## Giới Thiệu

Tài liệu này mô tả luồng CRUD (Create, Read, Update, Delete) cho Customer resource và cung cấp các ví dụ về phân quyền sử dụng hệ thống AWS-style policy.

---

## Flow CRUD Customer

### 1. LIST - Lấy danh sách customer
```
GET /api/customers/
→ Action: list → Mapped: "view"
→ Resource: "customer"
```

### 2. RETRIEVE - Lấy chi tiết customer
```
GET /api/customers/{id}/
→ Action: retrieve → Mapped: "view"
→ Resource: "customer"
```

### 3. CREATE - Tạo customer mới
```
POST /api/customers/
→ Action: create → Mapped: "create"
→ Resource: "customer"
→ Tự động set: created_by = request.user
```

### 4. UPDATE - Cập nhật customer
```
PUT /api/customers/{id}/
→ Action: update → Mapped: "change"
→ Resource: "customer"
```

### 5. PARTIAL_UPDATE - Cập nhật một phần
```
PATCH /api/customers/{id}/
→ Action: partial_update → Mapped: "change"
→ Resource: "customer"
```

### 6. DELETE - Xóa customer
```
DELETE /api/customers/{id}/
→ Action: destroy → Mapped: "delete"
→ Resource: "customer"
```

---

## Policy Examples - Phân Quyền Chi Tiết

### Example 1: Admin - Toàn quyền
**Mô tả**: Cho phép tất cả thao tác trên tất cả resource

```json
[
  {
    "Effect": "Allow",
    "Action": "*",
    "Resource": "*"
  }
]
```

**Test Cases**:
- Admin xem danh sách: ✓ PASS
- Admin tạo customer: ✓ PASS
- Admin sửa customer: ✓ PASS
- Admin xóa customer: ✓ PASS

---

### Example 2: Viewer - Chỉ xem
**Mô tả**: Chỉ được xem danh sách và chi tiết, không thao tác gì khác

```json
[
  {
    "Effect": "Allow",
    "Action": "view",
    "Resource": "customer"
  }
]
```

**Test Cases**:
- Viewer xem danh sách: ✓ PASS
- Viewer xem chi tiết: ✓ PASS
- Viewer tạo customer: ✗ DENY
- Viewer sửa customer: ✗ DENY
- Viewer xóa customer: ✗ DENY

---

### Example 3: Creator - Tạo & xem
**Mô tả**: Chỉ được tạo mới và xem, không được sửa/xóa

```json
[
  {
    "Effect": "Allow",
    "Action": ["view", "create"],
    "Resource": "customer"
  }
]
```

**Test Cases**:
- Creator xem danh sách: ✓ PASS
- Creator tạo customer: ✓ PASS
- Creator sửa customer: ✗ DENY
- Creator xóa customer: ✗ DENY

---

### Example 4: Owner Only - Chỉ thao tác customer do mình tạo
**Mô tả**: Được xem & sửa & xóa customer do chính mình tạo ra

```json
[
  {
    "Effect": "Allow",
    "Action": ["view", "change", "delete"],
    "Resource": "customer",
    "Condition": {
      "Bool": {
        "request.is_owner": true
      }
    }
  }
]
```

**Test Cases**:
- User xem customer do mình tạo: ✓ PASS
- User sửa customer do mình tạo: ✓ PASS
- User xóa customer do mình tạo: ✓ PASS
- User xem customer do người khác tạo: ✗ DENY
- User sửa customer do người khác tạo: ✗ DENY

---

### Example 5: Role-based - Staff chỉ xem
**Mô tả**: Chỉ user có role "staff" mới được xem

```json
[
  {
    "Effect": "Allow",
    "Action": "view",
    "Resource": "customer",
    "Condition": {
      "StringEquals": {
        "user.roles": "staff"
      }
    }
  }
]
```

**Test Cases**:
- User role=staff xem: ✓ PASS
- User role=viewer xem: ✗ DENY
- User role=admin xem: ✗ DENY (không có condition)

---

### Example 6: Multi-role - Nhiều role được phép
**Mô tả**: Chỉ user có role "manager" hoặc "sales" được tạo customer

```json
[
  {
    "Effect": "Allow",
    "Action": "create",
    "Resource": "customer",
    "Condition": {
      "In": {
        "user.roles": ["manager", "sales"]
      }
    }
  }
]
```

**Test Cases**:
- User role=manager tạo: ✓ PASS
- User role=sales tạo: ✓ PASS
- User role=viewer tạo: ✗ DENY
- User có nhiều role (nếu một trong số đó là manager): ✓ PASS

---

### Example 7: Deny Role - Cấm một role
**Mô tả**: Cấm user có role "intern" thao tác customer

```json
[
  {
    "Effect": "Deny",
    "Action": "*",
    "Resource": "customer",
    "Condition": {
      "In": {
        "user.roles": ["intern", "guest"]
      }
    }
  }
]
```

**Test Cases**:
- User role=intern xem: ✗ DENY
- User role=intern tạo: ✗ DENY
- User role=staff xem: ✓ PASS (nếu có allow khác)

---

### Example 8: Allow + Explicit Deny
**Mô tả**: Cho phép tất cả action nhưng cấm xóa

```json
[
  {
    "Effect": "Allow",
    "Action": "*",
    "Resource": "customer"
  },
  {
    "Effect": "Deny",
    "Action": "delete",
    "Resource": "customer"
  }
]
```

**Test Cases**:
- User xem: ✓ PASS
- User tạo: ✓ PASS
- User sửa: ✓ PASS
- User xóa: ✗ DENY (Deny luôn thắng)

---

### Example 9: Owner or Manager
**Mô tả**: Được sửa nếu là chủ sở hữu HOẶC có role manager

```json
[
  {
    "Effect": "Allow",
    "Action": "change",
    "Resource": "customer",
    "Condition": {
      "Or": [
        {
          "Bool": {
            "request.is_owner": true
          }
        },
        {
          "StringEquals": {
            "user.roles": "manager"
          }
        }
      ]
    }
  }
]
```

**Test Cases**:
- Owner sửa customer: ✓ PASS
- Non-owner but manager sửa: ✓ PASS
- Non-owner non-manager sửa: ✗ DENY

---

### Example 10: Owner AND Manager
**Mô tả**: Được xóa chỉ khi vừa là chủ sở hữu VÀ có role manager

```json
[
  {
    "Effect": "Allow",
    "Action": "delete",
    "Resource": "customer",
    "Condition": {
      "And": [
        {
          "Bool": {
            "request.is_owner": true
          }
        },
        {
          "StringEquals": {
            "user.roles": "manager"
          }
        }
      ]
    }
  }
]
```

**Test Cases**:
- Owner nhưng không phải manager: ✗ DENY
- Manager nhưng không phải owner: ✗ DENY
- Owner AND manager: ✓ PASS

---

### Example 11: Email Domain Restriction
**Mô tả**: Chỉ xem customer có email thuộc domain công ty

```json
[
  {
    "Effect": "Allow",
    "Action": "view",
    "Resource": "customer",
    "Condition": {
      "StringLike": {
        "obj.email": "*@company.com"
      }
    }
  }
]
```

**Test Cases**:
- Xem customer với email user@company.com: ✓ PASS
- Xem customer với email user@example.com: ✗ DENY

---

### Example 12: Phone Number Required
**Mô tả**: Chỉ tạo customer nếu phone không trống

```json
[
  {
    "Effect": "Allow",
    "Action": "create",
    "Resource": "customer",
    "Condition": {
      "Null": {
        "obj.phone": false
      }
    }
  }
]
```

**Test Cases**:
- Tạo customer có phone: ✓ PASS
- Tạo customer không có phone: ✗ DENY

---

### Example 13: ID Range - Chỉ xem customer cũ
**Mô tả**: Chỉ xem customer có ID < 1000 (customer cũ)

```json
[
  {
    "Effect": "Allow",
    "Action": "view",
    "Resource": "customer",
    "Condition": {
      "NumericLessThan": {
        "obj.id": 1000
      }
    }
  }
]
```

**Test Cases**:
- Xem customer ID=500: ✓ PASS
- Xem customer ID=2000: ✗ DENY

---

### Example 14: Numeric Comparison - Tạo nếu user ID >= 5
**Mô tả**: Chỉ user có ID từ 5 trở lên mới tạo customer

```json
[
  {
    "Effect": "Allow",
    "Action": "create",
    "Resource": "customer",
    "Condition": {
      "NumericGreaterThanEquals": {
        "user.id": 5
      }
    }
  }
]
```

**Test Cases**:
- User ID=10 tạo: ✓ PASS
- User ID=4 tạo: ✗ DENY

---

### Example 15: Username Pattern - Developer role
**Mô tả**: Chỉ user có username bắt đầu "dev-" được tạo customer

```json
[
  {
    "Effect": "Allow",
    "Action": "create",
    "Resource": "customer",
    "Condition": {
      "StringLike": {
        "user.username": "dev-*"
      }
    }
  }
]
```

**Test Cases**:
- User username=dev-alice tạo: ✓ PASS
- User username=dev-bob tạo: ✓ PASS
- User username=user1 tạo: ✗ DENY

---

### Example 16: Method-based - POST/PUT only
**Mô tả**: Chỉ cho phép tạo (POST), không cho phép qua GET

```json
[
  {
    "Effect": "Allow",
    "Action": "create",
    "Resource": "customer",
    "Condition": {
      "StringEquals": {
        "request.method": "POST"
      }
    }
  }
]
```

**Test Cases**:
- POST /api/customers/: ✓ PASS
- GET /api/customers/: ✗ DENY

---

### Example 17: Sales Department - Xem + Tạo + Sửa của mình
**Mô tả**: Sales được xem tất cả, tạo mới, sửa/xóa của mình

```json
[
  {
    "Effect": "Allow",
    "Action": "view",
    "Resource": "customer",
    "Condition": {
      "StringEquals": {
        "user.roles": "sales"
      }
    }
  },
  {
    "Effect": "Allow",
    "Action": ["create", "change", "delete"],
    "Resource": "customer",
    "Condition": {
      "And": [
        {
          "StringEquals": {
            "user.roles": "sales"
          }
        },
        {
          "Bool": {
            "request.is_owner": true
          }
        }
      ]
    }
  }
]
```

**Test Cases**:
- Sales xem tất cả customer: ✓ PASS
- Sales tạo customer: ✓ PASS
- Sales sửa customer của mình: ✓ PASS
- Sales sửa customer của người khác: ✗ DENY
- Sales xóa customer của mình: ✓ PASS

---

### Example 18: Manager - Full control trừ tạo admin
**Mô tả**: Manager được toàn quyền trừ không được tạo admin user

```json
[
  {
    "Effect": "Allow",
    "Action": "*",
    "Resource": "customer"
  },
  {
    "Effect": "Deny",
    "Action": "create",
    "Resource": "user",
    "Condition": {
      "StringEquals": {
        "user.roles": "manager"
      }
    }
  }
]
```

**Test Cases**:
- Manager xem customer: ✓ PASS
- Manager tạo customer: ✓ PASS
- Manager tạo user: ✗ DENY

---

### Example 19: Guest - Read-only toàn quyền
**Mô tả**: Guest được xem tất cả, không thay đổi gì

```json
[
  {
    "Effect": "Allow",
    "Action": "view",
    "Resource": "*"
  }
]
```

**Test Cases**:
- Guest xem customer: ✓ PASS
- Guest xem user: ✓ PASS
- Guest tạo/sửa/xóa: ✗ DENY

---

### Example 20: Auditor - Read-only + username pattern
**Mô tả**: Auditor xem customer nhưng chỉ nếu có username "auditor-*"

```json
[
  {
    "Effect": "Allow",
    "Action": "view",
    "Resource": "customer",
    "Condition": {
      "StringLike": {
        "user.username": "auditor-*"
      }
    }
  }
]
```

**Test Cases**:
- User auditor-john xem customer: ✓ PASS
- User auditor-jane xem customer: ✓ PASS
- User john xem customer: ✗ DENY

---

## Resource & Action Mapping

### Available Resources
- `user` - Người dùng (User model)
- `customer` - Khách hàng (Customer model)
- `role` - Vai trò (Role model)
- `policy` - Chính sách (Policy model)
- `userrole` - Gán role cho user (UserRole model)
- `*` - Tất cả resource

### Available Actions
- `view` - Xem (LIST, RETRIEVE)
- `create` - Tạo mới (CREATE)
- `change` - Sửa/cập nhật (UPDATE, PARTIAL_UPDATE)
- `delete` - Xóa (DELETE)
- `*` - Tất cả action

---

## Condition Variables

### User Variables
- `user.id` - ID của user (numeric)
- `user.username` - Username (string)
- `user.roles` - Danh sách roles (list of strings)
- `user.is_staff` - Có phải staff (boolean)
- `user.is_superuser` - Có phải superuser (boolean)

### Request Variables
- `request.method` - HTTP method (GET, POST, PUT, PATCH, DELETE)
- `request.is_owner` - User có phải chủ sở hữu object (boolean)

### Object Variables
- `obj.<field>` - Giá trị field của object (ví dụ: `obj.id`, `obj.email`, `obj.phone`)

---

## Condition Operators

| Operator | Kiểu | Mô tả | Ví dụ |
|----------|------|-------|--------|
| StringEquals | String | Bằng chính xác | `"admin"` |
| StringNotEquals | String | Không bằng | `"guest"` |
| StringLike | String | Khớp wildcard | `"dev-*"`, `"*@company.com"` |
| StringNotLike | String | Không khớp wildcard | `"temp-*"` |
| In | List | Trong danh sách | `["admin", "manager"]` |
| NotIn | List | Không trong danh sách | `["guest", "banned"]` |
| NumericEquals | Number | Bằng | `100` |
| NumericNotEquals | Number | Không bằng | `100` |
| NumericGreaterThan | Number | Lớn hơn | `10` |
| NumericGreaterThanEquals | Number | Lớn hơn hoặc bằng | `5` |
| NumericLessThan | Number | Nhỏ hơn | `1000` |
| NumericLessThanEquals | Number | Nhỏ hơn hoặc bằng | `100` |
| Bool | Boolean | Kiểm tra boolean | `true`, `false` |
| Null | Boolean | Kiểm tra null/exists | `true` (is null), `false` (not null) |
| And | Nested | Tất cả điều kiện con phải đúng | `[{...}, {...}]` |
| Or | Nested | Ít nhất một điều kiện con đúng | `[{...}, {...}]` |

---

## How Effect Works

### Allow
Cho phép thao tác nếu tất cả điều kiện khớp.

```json
{
  "Effect": "Allow",
  "Action": "create",
  "Resource": "customer"
}
```

### Deny
Cấm thao tác nếu tất cả điều kiện khớp. **Deny luôn thắng Allow**.

```json
{
  "Effect": "Deny",
  "Action": "delete",
  "Resource": "customer"
}
```

---

## Policy Evaluation Flow

1. Kiểm tra user được authenticate chưa → Nếu không → **DENY**
2. Kiểm tra superuser → Nếu có → **ALLOW**
3. Kiểm tra user có role → Nếu không → **DENY**
4. Duyệt các statement của role:
   - Kiểm tra Action khớp không (hỗ trợ wildcard)
   - Kiểm tra Resource khớp không (hỗ trợ wildcard)
   - Kiểm tra Condition (tất cả phải true)
   - Nếu matching: 
     - `Effect="Allow"` → đánh dấu allow
     - `Effect="Deny"` → đánh dấu deny
5. Nếu có deny → **DENY** (Deny thắng)
6. Nếu có allow → **ALLOW**
7. Nếu không match → **DENY** (default deny)

---

## Test & Debug

### Cách test policy
1. Tạo role với policy statement
2. Assign role cho user
3. Gọi API endpoint
4. Kiểm tra response (200 = PASS, 403 = DENY)

### Example Curl
```bash
# Login & get token
curl -X POST http://localhost:8000/api/token/ \
  -d "username=user1&password=pass123"

# Test GET customer (view)
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/api/customers/

# Test POST customer (create)
curl -X POST -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"full_name":"John","email":"john@test.com"}' \
  http://localhost:8000/api/customers/
```

---

## Best Practices

1. **Default Deny** - Hệ thống mặc định từ chối, chỉ allow khi chắc chắn
2. **Least Privilege** - Cấp quyền tối thiểu cần thiết
3. **Explicit Deny** - Nếu muốn cấm, dùng `Effect: Deny`
4. **Combine Conditions** - Dùng `And`/`Or` để tạo rule phức tạp
5. **Test Thoroughly** - Test tất cả trường hợp before deploy
6. **Document Policy** - Ghi chú rõ từng policy để dễ maintain

---

## Troubleshooting

**Q: Tại sao lúc Allow lúc Deny?**
A: Có thể có Deny statement. Deny luôn thắng.

**Q: Tại sao role mà không có quyền?**
A: Kiểm tra User có được assign role không (UserRole).

**Q: Condition chỉ kiểm tra 1 role?**
A: Dùng `In` hoặc `Or` để check nhiều role.

**Q: Làm sao để allow nếu là owner HOẶC manager?**
A: Dùng `Or` trong Condition.

---

## Kết Luận

Hệ thống policy hiện tại đủ linh hoạt để xử lý:
- ✓ Role-based access control (RBAC)
- ✓ Owner-based access control
- ✓ Attribute-based access control (ABAC) via Condition
- ✓ Complex logic với And/Or
- ✓ Deny override
- ✓ Wildcard matching

Đây là nền tảng tốt để mở rộng thêm rule phức tạp hơn nếu cần.
