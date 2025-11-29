# 🚀 Quick Start - OAuth Social Login

## Cài đặt nhanh trong 3 bước

### Bước 1: Cài đặt dependencies
```bash
python install_oauth.py
```

### Bước 2: Cập nhật database
```bash
python add_oauth_columns.py
```

### Bước 3: Cấu hình OAuth credentials

1. Copy file cấu hình mẫu:
```bash
copy .env.example .env
```

2. Mở file `.env` và điền thông tin OAuth:
```env
GOOGLE_CLIENT_ID=your-google-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-google-client-secret

FACEBOOK_CLIENT_ID=your-facebook-app-id
FACEBOOK_CLIENT_SECRET=your-facebook-app-secret
```

3. Để lấy Google và Facebook credentials, xem hướng dẫn chi tiết trong file: **OAUTH_SETUP_GUIDE.md**

### Bước 4: Chạy ứng dụng
```bash
python app.py
```

Mở trình duyệt: http://localhost:5000

## ✅ Kiểm tra

Vào trang đăng nhập (http://localhost:5000/login) và thử click:
- Nút "Google" để đăng nhập bằng Google
- Nút "Facebook" để đăng nhập bằng Facebook

## 📖 Hướng dẫn đầy đủ

Xem file **OAUTH_SETUP_GUIDE.md** để biết chi tiết về:
- Cách tạo Google OAuth App
- Cách tạo Facebook OAuth App
- Cấu hình Redirect URIs
- Xử lý lỗi
- Best practices bảo mật

## ⚠️ Lưu ý quan trọng

1. **Phải có Internet** để OAuth hoạt động
2. **Redirect URIs** phải chính xác tuyệt đối:
   - Development: `http://localhost:5000/auth/google/callback`
   - Development: `http://localhost:5000/auth/facebook/callback`
3. **Không commit file .env** lên Git
4. **Production phải dùng HTTPS**

## 🆘 Gặp lỗi?

### "Redirect URI mismatch"
→ Kiểm tra lại URL trong Google Console / Facebook Settings

### "Client ID not configured"
→ Kiểm tra file `.env` đã được tạo và có đầy đủ thông tin

### "Email not provided"
→ Cho phép quyền email khi Facebook/Google yêu cầu

Xem thêm trong **OAUTH_SETUP_GUIDE.md** phần "Xử lý lỗi thường gặp"
