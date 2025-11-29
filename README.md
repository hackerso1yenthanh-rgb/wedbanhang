# TechShop - Website Bán Hàng Python Flask

Một ứng dụng web bán hàng hoàn chỉnh được xây dựng bằng Python Flask với giao diện hiện đại và responsive.

## 🚀 Tính năng

### Người dùng
- **Đăng ký/Đăng nhập**: Hệ thống xác thực an toàn
- **Duyệt sản phẩm**: Xem danh sách và chi tiết sản phẩm
- **Tìm kiếm**: Tìm kiếm sản phẩm theo tên và mô tả
- **Lọc theo danh mục**: Lọc sản phẩm theo các danh mục
- **Giỏ hàng**: Thêm, xóa, cập nhật số lượng sản phẩm
- **Đặt hàng**: Quy trình thanh toán đơn giản
- **Theo dõi đơn hàng**: Xem lịch sử và trạng thái đơn hàng

### Quản trị
- **Dashboard admin**: Quản lý tổng quan
- **Quản lý sản phẩm**: Thêm, sửa, xóa sản phẩm
- **Quản lý đơn hàng**: Xem và cập nhật trạng thái đơn hàng
- **Quản lý người dùng**: Xem danh sách người dùng

## 🛠️ Công nghệ sử dụng

- **Backend**: Python Flask
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript
- **UI Framework**: Bootstrap 5
- **Icons**: Font Awesome
- **Security**: Werkzeug password hashing

## 📁 Cấu trúc dự án

```
wedbanhang/
├── app.py                 # File chính của Flask app
├── config.py             # Cấu hình ứng dụng
├── utils.py              # Các hàm tiện ích
├── requirements.txt      # Dependencies Python
├── shop.db              # Database SQLite (tự động tạo)
├── static/
│   ├── css/
│   │   └── style.css    # Custom CSS
│   ├── js/
│   │   └── script.js    # Custom JavaScript
│   └── images/          # Thư mục chứa ảnh sản phẩm
└── templates/
    ├── base.html        # Template cơ sở
    ├── index.html       # Trang chủ
    ├── products.html    # Danh sách sản phẩm
    ├── product_detail.html  # Chi tiết sản phẩm
    ├── login.html       # Đăng nhập
    ├── register.html    # Đăng ký
    ├── cart.html        # Giỏ hàng
    └── order_success.html   # Thông báo đặt hàng thành công
```

## ⚡ Cài đặt và chạy

### 1. Yêu cầu hệ thống
- Python 3.7 trở lên
- pip (Python package manager)

### 2. Cài đặt dependencies

```bash
# Clone hoặc tải project về máy
cd wedbanhang

# Cài đặt các thư viện cần thiết
pip install -r requirements.txt
```

### 3. Chạy ứng dụng

```bash
# Chạy Flask app
python app.py
```

Ứng dụng sẽ chạy tại: `http://localhost:5000`

### 4. Tài khoản demo

**Admin:**
- Username: `admin`
- Password: `admin123`

**Người dùng thường:**
- Đăng ký tài khoản mới hoặc tạo thêm users

## 📊 Database Schema

Ứng dụng sử dụng SQLite với các bảng:

- **users**: Thông tin người dùng
- **categories**: Danh mục sản phẩm
- **products**: Sản phẩm
- **orders**: Đơn hàng
- **order_items**: Chi tiết đơn hàng
- **cart**: Giỏ hàng tạm thời

## 🎨 Giao diện

- **Responsive design**: Tương thích với mọi thiết bị
- **Modern UI**: Giao diện hiện đại với Bootstrap 5
- **Dark/Light mode**: Hỗ trợ chế độ sáng/tối (tùy chọn)
- **Animations**: Hiệu ứng mượt mà
- **Loading states**: Trạng thái loading cho UX tốt hơn

## 🔧 Tính năng nâng cao

### Bảo mật
- Password hashing với Werkzeug
- CSRF protection
- Session management
- Input validation
- SQL injection prevention

### Performance
- Lazy loading cho hình ảnh
- CSS/JS minification
- Database indexing
- Caching (có thể mở rộng)

### User Experience
- Search suggestions
- Auto-complete
- Notifications
- Loading indicators
- Error handling

## 🚀 Triển khai

### Development
```bash
export FLASK_ENV=development
python app.py
```

### Production
1. Cập nhật `config.py` cho production
2. Sử dụng production WSGI server như Gunicorn
3. Cấu hình reverse proxy (Nginx)
4. Sử dụng production database (PostgreSQL/MySQL)

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 📝 Customization

### Thêm sản phẩm mới
1. Đăng nhập với tài khoản admin
2. Thêm sản phẩm qua interface hoặc trực tiếp database
3. Upload ảnh vào thư mục `static/images/`

### Thay đổi giao diện
- Chỉnh sửa file `static/css/style.css`
- Cập nhật templates trong thư mục `templates/`
- Thay đổi các biến CSS trong `:root` selector

### Cấu hình
- Cập nhật `config.py` cho các settings khác nhau
- Thay đổi database connection trong `utils.py`
- Cấu hình email trong `config.py` (nếu cần)

## 🐛 Troubleshooting

### Lỗi thường gặp

1. **Database locked**
   ```bash
   rm shop.db
   python app.py
   ```

2. **Port đã được sử dụng**
   ```python
   # Thay đổi port trong app.py
   app.run(debug=True, port=5001)
   ```

3. **Module not found**
   ```bash
   pip install -r requirements.txt
   ```

## 📈 Phát triển thêm

### Tính năng có thể thêm
- [ ] Payment gateway integration
- [ ] Email notifications
- [ ] Product reviews và ratings
- [ ] Wishlist/Favorites
- [ ] Advanced search filters
- [ ] Product recommendations
- [ ] Multi-language support
- [ ] API endpoints
- [ ] Mobile app support
- [ ] Social login
- [ ] Inventory management
- [ ] Sales analytics

### Cải thiện hiệu suất
- [ ] Redis caching
- [ ] Database optimization
- [ ] CDN cho static files
- [ ] Image optimization
- [ ] API rate limiting

## 📞 Hỗ trợ

Nếu bạn gặp vấn đề:

1. Kiểm tra log errors trong terminal
2. Xem lại cấu hình trong `config.py`
3. Đảm bảo đã cài đặt đầy đủ dependencies
4. Kiểm tra database permissions

## 📄 License

Dự án này được phát hành dưới MIT License. Bạn có thể sử dụng, chỉnh sửa và phân phối tự do.

## 🤝 Đóng góp

Mọi đóng góp đều được hoan nghênh:

1. Fork project
2. Tạo feature branch
3. Commit changes
4. Push to branch
5. Tạo Pull Request

---

**Tác giả**: Được phát triển với ❤️ bằng Python Flask

**Demo**: [Live Demo](http://localhost:5000) (chạy local)

**Phiên bản**: 1.0.0