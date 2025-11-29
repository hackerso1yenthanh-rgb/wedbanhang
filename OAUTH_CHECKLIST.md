# ✅ OAuth Social Login - Checklist

## Đã hoàn thành tự động

- [x] Cài đặt thư viện: authlib, requests-oauthlib, Flask-WTF, python-dotenv
- [x] Thêm cột `oauth_provider` và `oauth_id` vào bảng users
- [x] Tạo index trên database cho OAuth
- [x] Viết code OAuth trong app.py
- [x] Cập nhật UI trong login.html và register.html
- [x] Tạo file .env từ .env.example
- [x] Viết documentation đầy đủ

## Cần làm thủ công (15-20 phút)

### Bước 1: Tạo Google OAuth App (5-7 phút)
- [ ] Mở https://console.cloud.google.com/
- [ ] Đăng nhập tài khoản Google
- [ ] Tạo project mới (hoặc chọn project có sẵn)
- [ ] Enable "Google+ API" hoặc "Google Identity"
- [ ] Vào "APIs & Services" → "Credentials"
- [ ] Click "CREATE CREDENTIALS" → "OAuth client ID"
- [ ] Chọn "Web application"
- [ ] Thêm Authorized redirect URI: `http://localhost:5000/auth/google/callback`
- [ ] Copy **Client ID** vào file `.env` → `GOOGLE_CLIENT_ID=...`
- [ ] Copy **Client Secret** vào file `.env` → `GOOGLE_CLIENT_SECRET=...`

### Bước 2: Tạo Facebook OAuth App (5-7 phút)
- [ ] Mở https://developers.facebook.com/
- [ ] Đăng nhập tài khoản Facebook
- [ ] Click "My Apps" → "Create App"
- [ ] Chọn "Consumer" → Click "Next"
- [ ] Điền App Display Name: "TechShop" (hoặc tên khác)
- [ ] Trong dashboard, tìm "Facebook Login" → Click "Set Up"
- [ ] Chọn "Web" → Click Next cho đến hết
- [ ] Vào "Facebook Login" → "Settings"
- [ ] Thêm Valid OAuth Redirect URI: `http://localhost:5000/auth/facebook/callback`
- [ ] Click "Save Changes"
- [ ] Vào "Settings" → "Basic"
- [ ] Copy **App ID** vào file `.env` → `FACEBOOK_CLIENT_ID=...`
- [ ] Copy **App Secret** (click Show) vào file `.env` → `FACEBOOK_CLIENT_SECRET=...`

### Bước 3: Test ứng dụng (3-5 phút)
- [ ] Chạy: `python app.py`
- [ ] Mở trình duyệt: http://localhost:5000/login
- [ ] Test đăng nhập Google:
  - [ ] Click nút "Google"
  - [ ] Chọn tài khoản Google
  - [ ] Cho phép quyền email và profile
  - [ ] Kiểm tra được redirect về trang chủ và đã đăng nhập
- [ ] Test đăng nhập Facebook:
  - [ ] Logout khỏi hệ thống
  - [ ] Click nút "Facebook"
  - [ ] Đăng nhập Facebook (nếu chưa login)
  - [ ] Cho phép quyền email và public profile
  - [ ] Kiểm tra được redirect về trang chủ và đã đăng nhập

## Xử lý lỗi thường gặp

### "Redirect URI mismatch"
- [ ] Kiểm tra URL trong Google Console / Facebook Settings
- [ ] Phải chính xác tuyệt đối: `http://localhost:5000/auth/google/callback`
- [ ] Bao gồm cả http://, port, và path đầy đủ

### "Client ID not configured"
- [ ] Kiểm tra file `.env` có tồn tại
- [ ] Kiểm tra GOOGLE_CLIENT_ID và FACEBOOK_CLIENT_ID đã điền
- [ ] Restart server sau khi sửa .env

### "Email not provided by Facebook"
- [ ] Trong Facebook App Settings, kiểm tra permission "email" được yêu cầu
- [ ] Khi login, nhớ cho phép quyền email

## Files quan trọng

📖 **Đọc trước khi bắt đầu:**
- `OAUTH_QUICKSTART.md` - Hướng dẫn nhanh
- `OAUTH_SETUP_GUIDE.md` - Hướng dẫn chi tiết từng bước

📝 **Reference:**
- `OAUTH_IMPLEMENTATION_SUMMARY.md` - Tóm tắt tính năng
- `.env` - File cấu hình (điền credentials vào đây)

🔧 **Scripts:**
- `install_oauth.py` - Đã chạy (cài đặt dependencies)
- `add_oauth_columns.py` - Đã chạy (update database)

## Timeline ước tính

| Công việc | Thời gian | Trạng thái |
|-----------|-----------|------------|
| Cài đặt dependencies | ~1 phút | ✅ Xong |
| Update database | ~5 giây | ✅ Xong |
| Viết code | ~30 phút | ✅ Xong |
| Tạo Google OAuth App | 5-7 phút | ⏳ Cần làm |
| Tạo Facebook OAuth App | 5-7 phút | ⏳ Cần làm |
| Test và verify | 3-5 phút | ⏳ Cần làm |
| **TỔNG** | **~20 phút** | **80% xong** |

## Sau khi hoàn thành

✨ Người dùng của bạn sẽ có thể:
- Đăng nhập bằng Google với 1 click
- Đăng nhập bằng Facebook với 1 click
- Không cần nhớ password
- Trải nghiệm đăng nhập nhanh và tiện lợi

🎉 Chúc bạn cấu hình thành công!

---

❓ **Cần hỗ trợ?** Đọc file `OAUTH_SETUP_GUIDE.md` phần "Xử lý lỗi thường gặp"
