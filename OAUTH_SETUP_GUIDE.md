# Hướng dẫn cài đặt đăng nhập Google và Facebook

## 🎯 Tổng quan
Hệ thống đã được cài đặt OAuth 2.0 cho phép người dùng đăng nhập bằng tài khoản Google hoặc Facebook thay vì phải tạo tài khoản mới.

## 📋 Các bước chuẩn bị

### 1. Cài đặt thư viện cần thiết

```bash
pip install authlib requests-oauthlib Flask-WTF
```

Hoặc cài đặt từ file requirements.txt:

```bash
pip install -r requirements.txt
```

### 2. Chạy migration để thêm cột OAuth vào database

```bash
python add_oauth_columns.py
```

Script này sẽ thêm 2 cột mới vào bảng `users`:
- `oauth_provider` (TEXT) - Lưu nhà cung cấp OAuth (google/facebook)
- `oauth_id` (TEXT) - Lưu ID user từ nhà cung cấp OAuth

### 3. Tạo OAuth App trên Google

#### Bước 1: Truy cập Google Cloud Console
- Mở https://console.cloud.google.com/
- Đăng nhập bằng tài khoản Google

#### Bước 2: Tạo Project mới (nếu chưa có)
- Click "Select a project" → "NEW PROJECT"
- Đặt tên project: "TechShop" (hoặc tên khác)
- Click "CREATE"

#### Bước 3: Kích hoạt Google+ API
- Vào menu "APIs & Services" → "Library"
- Tìm "Google+ API" hoặc "Google Identity"
- Click "ENABLE"

#### Bước 4: Tạo OAuth 2.0 Credentials
- Vào "APIs & Services" → "Credentials"
- Click "CREATE CREDENTIALS" → "OAuth client ID"
- Chọn "Application type": **Web application**
- Đặt tên: "TechShop Web Client"

#### Bước 5: Cấu hình Authorized redirect URIs
Thêm các URL sau:

**Cho môi trường development:**
```
http://localhost:5000/auth/google/callback
```

**Cho môi trường production (thay your-domain.com bằng domain của bạn):**
```
https://your-domain.com/auth/google/callback
```

#### Bước 6: Lưu Client ID và Client Secret
- Sau khi tạo xong, bạn sẽ nhận được:
  - **Client ID**: Cái này giống như `123456789-abc123.apps.googleusercontent.com`
  - **Client Secret**: Cái này giống như `GOCSPX-abc123xyz...`
- **QUAN TRỌNG**: Lưu lại 2 giá trị này để dùng ở bước sau

### 4. Tạo OAuth App trên Facebook

#### Bước 1: Truy cập Facebook Developers
- Mở https://developers.facebook.com/
- Đăng nhập bằng tài khoản Facebook

#### Bước 2: Tạo App mới
- Click "My Apps" → "Create App"
- Chọn "Consumer" → Click "Next"
- Điền thông tin:
  - **App Display Name**: TechShop
  - **App Contact Email**: email của bạn
- Click "Create App"

#### Bước 3: Thêm Facebook Login
- Trong dashboard app, tìm "Facebook Login" → Click "Set Up"
- Chọn "Web"
- Không cần làm theo hướng dẫn, nhấn "Next" cho đến hết

#### Bước 4: Cấu hình OAuth Redirect URIs
- Vào "Facebook Login" → "Settings"
- Trong "Valid OAuth Redirect URIs", thêm:

**Cho development:**
```
http://localhost:5000/auth/facebook/callback
```

**Cho production:**
```
https://your-domain.com/auth/facebook/callback
```

- Click "Save Changes"

#### Bước 5: Lấy App ID và App Secret
- Vào "Settings" → "Basic"
- Lưu lại:
  - **App ID**: Dạng số như `1234567890123456`
  - **App Secret**: Click "Show" để xem, dạng chuỗi ngẫu nhiên
- **QUAN TRỌNG**: Lưu lại 2 giá trị này

#### Bước 6: Chuyển App sang chế độ Live (cho production)
- Trong "Settings" → "Basic"
- Tìm "App Mode" ở đầu trang
- Toggle từ "Development" sang "Live"
- Trả lời các câu hỏi bảo mật (nếu có)

### 5. Cấu hình biến môi trường

#### Bước 1: Tạo file .env
- Copy file `.env.example` thành `.env`:

```bash
copy .env.example .env
```

#### Bước 2: Điền thông tin OAuth
Mở file `.env` và cập nhật các giá trị sau:

```env
# Google OAuth
GOOGLE_CLIENT_ID=123456789-abc123.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-abc123xyz...

# Facebook OAuth
FACEBOOK_CLIENT_ID=1234567890123456
FACEBOOK_CLIENT_SECRET=abc123def456...

# Flask Secret Key (tạo mới một chuỗi ngẫu nhiên phức tạp)
SECRET_KEY=your-random-secret-key-here
```

**Lưu ý**: 
- Thay các giá trị `your-...` bằng giá trị thực tế từ bước 3 và 4
- Không commit file `.env` lên Git (file này đã được thêm vào .gitignore)

#### Bước 3: Tạo SECRET_KEY mạnh (khuyến nghị)
Chạy lệnh sau trong Python để tạo secret key ngẫu nhiên:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy kết quả vào `SECRET_KEY` trong file `.env`

## 🚀 Chạy ứng dụng

### Development (localhost)

```bash
python app.py
```

hoặc

```bash
python run.py
```

Mở trình duyệt tại: http://localhost:5000

### Production

1. **Cập nhật Redirect URIs**: Đổi từ `localhost:5000` thành domain thực tế trong Google Console và Facebook Settings

2. **Set biến môi trường production**:
```env
FLASK_ENV=production
FLASK_DEBUG=False
```

3. **Sử dụng HTTPS**: OAuth yêu cầu HTTPS cho production

4. **Deploy**: Deploy lên server (Heroku, AWS, VPS, etc.)

## 🧪 Kiểm tra hoạt động

### Test Google Login
1. Vào trang đăng nhập: http://localhost:5000/login
2. Click nút "Google"
3. Chọn tài khoản Google
4. Cho phép quyền truy cập email và profile
5. Sẽ được redirect về trang chủ và đăng nhập thành công

### Test Facebook Login
1. Vào trang đăng nhập: http://localhost:5000/login
2. Click nút "Facebook"
3. Đăng nhập Facebook (nếu chưa đăng nhập)
4. Cho phép quyền truy cập email và public profile
5. Sẽ được redirect về trang chủ và đăng nhập thành công

## 🔧 Cách hoạt động

### Luồng xử lý Google OAuth:
1. User click "Đăng nhập bằng Google"
2. Redirect đến Google để xác thực
3. Google redirect về `/auth/google/callback` với token
4. Hệ thống lấy thông tin user (email, name, google_id)
5. Kiểm tra email đã tồn tại chưa:
   - **Có**: Cập nhật `oauth_provider='google'` và `oauth_id`
   - **Không**: Tạo user mới với `oauth_provider='google'`
6. Lưu session và đăng nhập

### Luồng xử lý Facebook OAuth:
Tương tự như Google, nhưng dùng Facebook Graph API

### Database Schema:
```sql
users table:
- id (INTEGER PRIMARY KEY)
- username (TEXT)
- email (TEXT)
- password (TEXT) -- Để trống nếu đăng nhập qua OAuth
- oauth_provider (TEXT) -- 'google' / 'facebook' / NULL
- oauth_id (TEXT) -- ID từ Google/Facebook
- full_name (TEXT)
- is_admin (INTEGER)
- ...
```

## ❗ Xử lý lỗi thường gặp

### Lỗi: "Redirect URI mismatch"
**Nguyên nhân**: URL callback không khớp với cấu hình trong Google/Facebook Console

**Cách fix**:
- Kiểm tra lại Authorized Redirect URIs trong console
- Đảm bảo URL chính xác tuyệt đối (bao gồm cả http/https, port)
- Development: `http://localhost:5000/auth/google/callback`
- Production: `https://yourdomain.com/auth/google/callback`

### Lỗi: "CSRF token missing"
**Nguyên nhân**: Authlib yêu cầu SECRET_KEY để mã hóa state token

**Cách fix**:
- Đảm bảo đã set `SECRET_KEY` trong file `.env`
- Hoặc app.py sẽ tự động tạo random key

### Lỗi: "Email not provided by Facebook"
**Nguyên nhân**: User không cho phép quyền truy cập email

**Cách fix**:
- Trong Facebook App Settings → Permissions, đảm bảo `email` được yêu cầu
- Khi test, nhớ cho phép quyền email khi Facebook hỏi

### Lỗi: "Google OAuth not configured"
**Nguyên nhân**: Chưa set `GOOGLE_CLIENT_ID` trong `.env`

**Cách fix**:
- Tạo file `.env` từ `.env.example`
- Điền đầy đủ Google Client ID và Secret

## 🔒 Bảo mật

### Những điều PHẢI làm:
1. ✅ **Không commit** file `.env` lên Git (đã có trong .gitignore)
2. ✅ **Đổi SECRET_KEY** khi deploy production
3. ✅ **Sử dụng HTTPS** khi deploy (OAuth yêu cầu)
4. ✅ **Giới hạn Redirect URIs** chỉ những domain tin cậy
5. ✅ **Validate email** từ OAuth provider trước khi tạo user

### Những điều KHÔNG NÊN làm:
1. ❌ Không share Client Secret công khai
2. ❌ Không dùng `SECRET_KEY` mặc định
3. ❌ Không tắt CSRF protection
4. ❌ Không cho phép redirect đến domain ngoài

## 📚 Tài liệu tham khảo

- **Google OAuth**: https://developers.google.com/identity/protocols/oauth2
- **Facebook Login**: https://developers.facebook.com/docs/facebook-login
- **Authlib Documentation**: https://docs.authlib.org/en/latest/
- **Flask OAuth Client**: https://docs.authlib.org/en/latest/client/flask.html

## 💡 Tips

### Lấy thêm thông tin từ Google
Thay đổi scope trong `app.py`:
```python
client_kwargs={
    'scope': 'openid email profile https://www.googleapis.com/auth/user.birthday.read'
}
```

### Lấy avatar từ Google
Trong `google_callback()`, thêm:
```python
picture_url = user_info.get('picture')
```

### Lấy thêm thông tin từ Facebook
Thay đổi fields trong `facebook_callback()`:
```python
resp = facebook.get('me?fields=id,name,email,picture,birthday,gender')
```

## 🆘 Hỗ trợ

Nếu gặp vấn đề:
1. Kiểm tra console log (terminal và browser DevTools)
2. Kiểm tra lại các bước cấu hình OAuth
3. Đảm bảo tất cả dependencies đã được cài đặt
4. Kiểm tra file `.env` đã được tạo và có đầy đủ thông tin

---

**Lưu ý cuối cùng**: Khi chuyển sang production, nhớ cập nhật lại tất cả Redirect URIs từ localhost thành domain thực tế!
