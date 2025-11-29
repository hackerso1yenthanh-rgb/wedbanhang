# 📚 Hướng dẫn quản lý Admin - TechShop

## 🏗️ Cấu trúc mới của hệ thống Admin

### 📁 File Structure (Đã tái cấu trúc)

```
wedbanhang/
├── app.py                      # File chính - Routes người dùng
├── admin_routes.py             # ✨ MỚI - Tất cả routes admin
├── config.py                   # Cấu hình
├── utils.py                    # Helper functions
└── templates/
    └── admin/
        ├── base.html           # Layout admin
        ├── dashboard.html      # Dashboard tổng quan
        ├── products.html       # ✨ MỚI - Danh sách sản phẩm
        ├── product_form.html   # ✨ MỚI - Form thêm/sửa sản phẩm
        ├── orders.html         # ✨ MỚI - Danh sách đơn hàng
        ├── order_detail.html   # ✨ MỚI - Chi tiết đơn hàng
        ├── banners.html        # Quản lý banners
        ├── banner_form.html    # Form banner
        ├── categories.html     # ✨ MỚI - Quản lý danh mục
        ├── users.html          # ✨ MỚI - Quản lý người dùng
        └── settings.html       # ✨ MỚI - Cài đặt hệ thống
```

---

## 🎯 Các tính năng Admin đã được tái cấu trúc

### 1️⃣ **QUẢN LÝ SẢN PHẨM** (`/admin/products`)

#### Chức năng:
- ✅ Xem danh sách tất cả sản phẩm
- ✅ Thêm sản phẩm mới với upload ảnh
- ✅ Sửa thông tin sản phẩm
- ✅ Xóa sản phẩm (kèm xóa ảnh)
- ✅ Hiển thị trạng thái tồn kho (Hết hàng, Sắp hết, Còn hàng)

#### Routes:
```python
GET  /admin/products                 # Danh sách
GET  /admin/products/add             # Form thêm
POST /admin/products/add             # Xử lý thêm
GET  /admin/products/<id>/edit       # Form sửa
POST /admin/products/<id>/edit       # Xử lý sửa
POST /admin/products/<id>/delete     # Xóa
```

---

### 2️⃣ **QUẢN LÝ ĐƠN HÀNG** (`/admin/orders`)

#### Chức năng:
- ✅ Xem danh sách đơn hàng
- ✅ Lọc theo trạng thái (Chờ xử lý, Đang xử lý, Đã giao, Đã hủy)
- ✅ Xem chi tiết đơn hàng
- ✅ Cập nhật trạng thái đơn hàng

#### Routes:
```python
GET  /admin/orders                         # Danh sách
GET  /admin/orders?status=pending          # Lọc theo trạng thái
GET  /admin/orders/<id>                    # Chi tiết
POST /admin/orders/<id>/update-status      # Cập nhật trạng thái
```

#### Trạng thái đơn hàng:
- `pending` - Chờ xử lý (màu vàng)
- `processing` - Đang xử lý (màu xanh dương)
- `shipped` - Đang giao (màu xanh)
- `delivered` - Đã giao (màu xanh lá)
- `cancelled` - Đã hủy (màu đỏ)

---

### 3️⃣ **QUẢN LÝ BANNER** (`/admin/banners`)

#### Chức năng:
- ✅ Quản lý banner theo loại và vị trí
- ✅ Thêm/sửa/xóa banner
- ✅ Upload ảnh banner
- ✅ Bật/tắt hiển thị
- ✅ Sắp xếp thứ tự

#### Loại banner:
- **main** - Banner carousel chính
- **side** - Banner bên phải
- **promotion** - Banner khuyến mãi (giữa)
- **deal** - Banner deal (dưới cùng)

#### Routes:
```python
GET  /admin/banners                 # Danh sách
GET  /admin/banners/add             # Form thêm
POST /admin/banners/add             # Xử lý thêm
GET  /admin/banners/<id>/edit       # Form sửa
POST /admin/banners/<id>/edit       # Xử lý sửa
POST /admin/banners/<id>/delete     # Xóa
```

---

### 4️⃣ **QUẢN LÝ DANH MỤC** (`/admin/categories`)

#### Chức năng:
- ✅ Xem danh sách danh mục
- ✅ Thêm danh mục mới
- ✅ Sửa danh mục (Modal)
- ✅ Xóa danh mục (kiểm tra sản phẩm liên quan)

#### Routes:
```python
GET  /admin/categories                    # Danh sách
POST /admin/categories/add                # Thêm
POST /admin/categories/<id>/edit          # Sửa
POST /admin/categories/<id>/delete        # Xóa
```

---

### 5️⃣ **QUẢN LÝ NGƯỜI DÙNG** (`/admin/users`)

#### Chức năng:
- ✅ Xem danh sách người dùng
- ✅ Phân quyền admin/user
- ✅ Bảo vệ không thể thay đổi quyền của chính mình

#### Routes:
```python
GET  /admin/users                           # Danh sách
POST /admin/users/<id>/toggle-admin         # Bật/tắt admin
```

---

### 6️⃣ **CÀI ĐẶT HỆ THỐNG** (`/admin/settings`)

#### Chức năng:
- ✅ Cấu hình thông tin website
- ✅ Cài đặt liên hệ (email, phone)
- ✅ Link mạng xã hội
- ✅ Cấu hình banner auto-slide
- ✅ Số sản phẩm hiển thị/trang

#### Routes:
```python
GET  /admin/settings                # Trang cài đặt
POST /admin/settings/update         # Cập nhật
```

---

## 🔐 Bảo mật

### Decorator `@admin_required`
```python
@admin_required  # Chỉ admin mới truy cập được
def protected_route():
    pass
```

### Kiểm tra:
1. User đã đăng nhập chưa
2. User có quyền admin không (is_admin = 1)
3. Redirect về trang chủ nếu không có quyền

---

## 🎨 Giao diện Admin

### Màu sắc theo trạng thái:
- **Thành công** - Badge xanh lá (`bg-success`)
- **Cảnh báo** - Badge vàng (`bg-warning`)
- **Nguy hiểm** - Badge đỏ (`bg-danger`)
- **Thông tin** - Badge xanh dương (`bg-info`)
- **Chính** - Badge xanh (`bg-primary`)

### Icons (Font Awesome):
- 📦 `fa-box` - Sản phẩm
- 🛒 `fa-shopping-cart` - Đơn hàng
- 🖼️ `fa-images` - Banners
- 📑 `fa-list` - Danh mục
- 👥 `fa-users` - Người dùng
- ⚙️ `fa-cogs` - Cài đặt

---

## 📝 Hướng dẫn sử dụng

### Thêm sản phẩm mới:
1. Vào `/admin/products`
2. Click **"Thêm sản phẩm mới"**
3. Điền thông tin (Tên, Giá, Danh mục, Tồn kho)
4. Upload ảnh (JPG, PNG, GIF, WEBP - Max 16MB)
5. Click **"Thêm mới"**

### Quản lý đơn hàng:
1. Vào `/admin/orders`
2. Click vào đơn hàng để xem chi tiết
3. Cập nhật trạng thái từ dropdown
4. Click **"Cập nhật trạng thái"**

### Quản lý banner:
1. Vào `/admin/banners`
2. Chọn loại banner: Main, Side, Promotion, Deal
3. Chọn vị trí: carousel, top-right, bottom...
4. Upload ảnh banner
5. Thiết lập màu nền, màu chữ
6. Bật/tắt hiển thị

### Quản lý danh mục:
1. Vào `/admin/categories`
2. Thêm danh mục mới ở form bên phải
3. Sửa bằng cách click icon Edit (mở Modal)
4. Xóa (kiểm tra không có sản phẩm)

---

## 🚀 Ưu điểm của cấu trúc mới

### ✅ Dễ bảo trì:
- Code admin tách riêng file `admin_routes.py`
- Mỗi chức năng có route rõ ràng
- Template tổ chức theo module

### ✅ Dễ mở rộng:
- Thêm chức năng mới: Tạo route trong `admin_routes.py`
- Tạo template tương ứng trong `templates/admin/`
- Không ảnh hưởng code user

### ✅ Bảo mật tốt:
- Mọi route admin đều có `@admin_required`
- Kiểm tra quyền trước khi xử lý
- Validate input đầy đủ

### ✅ UX tốt:
- Giao diện thống nhất
- Badge màu sắc rõ ràng
- Confirm trước khi xóa
- Flash message sau mỗi hành động

---

## 🔧 Tùy chỉnh

### Thêm chức năng admin mới:

1. **Thêm route trong `admin_routes.py`:**
```python
@admin_bp.route('/new-feature')
@admin_required
def new_feature():
    return render_template('admin/new_feature.html')
```

2. **Tạo template `templates/admin/new_feature.html`:**
```html
{% extends "admin/base.html" %}
{% block admin_content %}
    <!-- Nội dung của bạn -->
{% endblock %}
```

3. **Thêm link vào sidebar (trong `admin/base.html`):**
```html
<li class="nav-item">
    <a class="nav-link" href="{{ url_for('admin.new_feature') }}">
        <i class="fas fa-icon"></i> Tính năng mới
    </a>
</li>
```

---

## 📊 Database Tables được quản lý

1. **products** - Sản phẩm
2. **orders** - Đơn hàng
3. **order_items** - Chi tiết đơn hàng
4. **banners** - Banner quảng cáo
5. **categories** - Danh mục sản phẩm
6. **users** - Người dùng
7. **admin_settings** - Cài đặt hệ thống
8. **cart** - Giỏ hàng (readonly)

---

## 🎓 Best Practices

### DO ✅:
- Luôn kiểm tra quyền admin
- Validate input trước khi lưu DB
- Xóa file ảnh cũ khi upload mới
- Hiển thị flash message sau mỗi action
- Confirm trước khi xóa

### DON'T ❌:
- Không hardcode giá trị
- Không skip validation
- Không để lộ thông tin nhạy cảm
- Không xóa dữ liệu mà không kiểm tra liên kết

---

## 📞 Support

Nếu cần thêm chức năng hoặc gặp vấn đề:

1. Kiểm tra log trong terminal
2. Xem Flash messages trên UI
3. Kiểm tra database có dữ liệu đúng không
4. Review lại code trong `admin_routes.py`

---

**Tác giả**: Được tái cấu trúc để dễ quản lý và mở rộng  
**Version**: 2.0 - Chuyên nghiệp hóa  
**Date**: November 22, 2025
