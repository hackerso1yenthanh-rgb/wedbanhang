# 🚀 HƯỚNG DẪN DEPLOY LÊN PYTHONANYWHERE

## 🎯 TỔNG QUAN

**PythonAnywhere** là nền tảng hosting Python dễ sử dụng nhất, phù hợp cho người mới bắt đầu.

### ✅ Ưu điểm:
- Miễn phí hoặc $5/tháng
- Không cần setup phức tạp
- Deploy trong 15-30 phút
- SSL/HTTPS tự động
- Console trực tuyến

### ❌ Hạn chế:
- Tài khoản free không dùng được custom domain (dùng subdomain .pythonanywhere.com)
- Upgrade $5/tháng để dùng domain riêng

---

## 📋 BƯỚC 1: TẠO TÀI KHOẢN

### 1. Đăng ký
1. Truy cập: https://www.pythonanywhere.com/registration/register/beginner/
2. Điền thông tin:
   - **Username**: Chọn tên (sẽ là subdomain của bạn)
   - **Email**: Email của bạn
   - **Password**: Mật khẩu mạnh
3. Click **Register**
4. Xác nhận email

### 2. Đăng nhập
- Truy cập: https://www.pythonanywhere.com/login/
- Đăng nhập với tài khoản vừa tạo

---

## 📦 BƯỚC 2: UPLOAD CODE

### Phương án A: Dùng GitHub (KHUYÊN DÙNG)

#### 1. Push code lên GitHub trước
```powershell
# Trên máy Windows của bạn
cd C:\Users\Admin\Desktop\wedbanhang

# Tạo .gitignore
@"
__pycache__/
*.pyc
*.pyo
*.db
.venv/
venv/
.env
*.log
.DS_Store
"@ | Out-File -FilePath .gitignore -Encoding utf8

# Khởi tạo Git (nếu chưa có)
git init
git add .
git commit -m "Initial commit - ready for PythonAnywhere"

# Tạo repo trên GitHub và push
# Vào github.com → New repository → Tạo repo mới (ví dụ: wedbanhang)
git remote add origin https://github.com/your-username/wedbanhang.git
git branch -M main
git push -u origin main
```

#### 2. Clone từ GitHub trên PythonAnywhere
1. Vào **Dashboard** → **Consoles** → **Bash**
2. Chạy lệnh:
```bash
# Clone repo
git clone https://github.com/your-username/wedbanhang.git
cd wedbanhang

# Kiểm tra files
ls -la
```

### Phương án B: Upload trực tiếp

#### 1. Nén project
```powershell
# Trên Windows
cd C:\Users\Admin\Desktop
Compress-Archive -Path wedbanhang\* -DestinationPath wedbanhang.zip -Force
```

#### 2. Upload
1. Vào **Files** tab
2. Click **Upload a file**
3. Chọn file `wedbanhang.zip`
4. Sau khi upload xong, vào **Bash console**:
```bash
unzip wedbanhang.zip -d wedbanhang
cd wedbanhang
ls -la
```

---

## 🔧 BƯỚC 3: SETUP VIRTUAL ENVIRONMENT

### 1. Tạo virtual environment
```bash
# Trong Bash console
cd ~/wedbanhang
python3.10 -m venv venv
source venv/bin/activate

# Kiểm tra Python version
python --version  # Phải là Python 3.10.x
```

### 2. Cài đặt dependencies
```bash
# Cài packages từ requirements.txt
pip install --upgrade pip
pip install -r requirements.txt

# Nếu có lỗi với flask-talisman, bỏ qua (không bắt buộc)
pip install flask-talisman || true

# Kiểm tra đã cài đủ chưa
pip list
```

### 3. Tạo file .env
```bash
# Tạo file .env
nano .env
```

Nhập nội dung (nhấn Ctrl+O để save, Ctrl+X để thoát):
```env
SECRET_KEY=pythonanywhere-secret-key-change-this-to-random-string
FLASK_ENV=production
FLASK_DEBUG=False
DATABASE_PATH=/home/yourusername/wedbanhang/shop.db

# Email (optional)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# OAuth (optional)
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
FACEBOOK_CLIENT_ID=
FACEBOOK_CLIENT_SECRET=
```

**⚠️ Lưu ý:** Thay `yourusername` bằng username PythonAnywhere của bạn!

### 4. Tạo SECRET_KEY ngẫu nhiên
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```
Copy kết quả và paste vào file `.env` thay thế phần `SECRET_KEY`

---

## 🌐 BƯỚC 4: TẠO WEB APP

### 1. Tạo Web App
1. Vào **Web** tab
2. Click **Add a new web app**
3. Click **Next** (chọn domain mặc định)
4. Chọn **Manual configuration** (KHÔNG chọn Flask!)
5. Chọn **Python 3.10**
6. Click **Next**

### 2. Cấu hình cơ bản
Sau khi tạo xong, bạn sẽ thấy trang cấu hình:

#### Source code:
```
/home/yourusername/wedbanhang
```

#### Working directory:
```
/home/yourusername/wedbanhang
```

#### Virtualenv:
```
/home/yourusername/wedbanhang/venv
```

### 3. Cấu hình Static Files
Trong phần **Static files**, click **Add new static file mapping**:

| URL | Directory |
|-----|-----------|
| `/static/` | `/home/yourusername/wedbanhang/static` |

Click **Reload** để lưu.

---

## 📝 BƯỚC 5: CẤU HÌNH WSGI FILE

### 1. Mở WSGI file
- Trong **Web** tab, tìm mục **Code**
- Click vào link **WSGI configuration file** (thường là `/var/www/yourusername_pythonanywhere_com_wsgi.py`)

### 2. Xóa toàn bộ nội dung cũ và thay bằng:
```python
# +++++++++++ FLASK +++++++++++
import sys
import os
from dotenv import load_dotenv

# Thêm đường dẫn project vào sys.path
project_home = '/home/yourusername/wedbanhang'
if project_home not in sys.path:
    sys.path = [project_home] + sys.path

# Load environment variables
project_folder = os.path.expanduser(project_home)
load_dotenv(os.path.join(project_folder, '.env'))

# Import Flask app
from app import app as application

# Set production environment
os.environ['FLASK_ENV'] = 'production'
```

**⚠️ Lưu ý:** Thay `yourusername` bằng username của bạn!

### 3. Save file
- Click **Save** (góc trên bên phải)

---

## 🗄️ BƯỚC 6: KHỞI TẠO DATABASE

### 1. Chạy init database
```bash
# Trong Bash console
cd ~/wedbanhang
source venv/bin/activate
python -c "from app import init_db; init_db()"

# Kiểm tra database đã tạo
ls -la shop.db
```

### 2. Import dữ liệu mẫu (optional)
```bash
# Nếu có file shop.db sẵn từ local, upload lên và overwrite
# Hoặc chạy các script init:
python init_footer.py
python init_homepage_categories.py
python init_popup.py
python init_social_chat.py
# ... các script init khác
```

### 3. Set permissions
```bash
chmod 664 shop.db
```

---

## 🚀 BƯỚC 7: RELOAD VÀ TEST

### 1. Reload web app
1. Vào **Web** tab
2. Click nút **Reload yourusername.pythonanywhere.com** (màu xanh lá lớn)
3. Đợi 5-10 giây

### 2. Truy cập website
- Mở trình duyệt: `https://yourusername.pythonanywhere.com`
- Website phải hiển thị trang chủ

### 3. Test các chức năng
- ✅ Trang chủ hiển thị
- ✅ Xem sản phẩm
- ✅ Đăng ký tài khoản
- ✅ Đăng nhập
- ✅ Thêm vào giỏ hàng
- ✅ Admin panel: `/admin`

---

## 🔐 BƯỚC 8: BẢO MẬT & TỐI ƯU

### 1. Đổi mật khẩu admin
```bash
cd ~/wedbanhang
source venv/bin/activate
python
```

```python
from werkzeug.security import generate_password_hash
import sqlite3

# Tạo mật khẩu mới
new_password = "MatKhauManh123!"
hashed = generate_password_hash(new_password)
print(hashed)

# Update vào database
conn = sqlite3.connect('shop.db')
cursor = conn.cursor()
cursor.execute("UPDATE users SET password = ? WHERE username = 'admin'", (hashed,))
conn.commit()
conn.close()
print("✅ Đã đổi mật khẩu admin!")
exit()
```

### 2. Kiểm tra .env
```bash
cat .env
# Đảm bảo:
# - SECRET_KEY là chuỗi ngẫu nhiên
# - FLASK_ENV=production
# - FLASK_DEBUG=False
```

### 3. Kiểm tra logs
- Vào **Web** tab
- Click vào **Error log** để xem lỗi (nếu có)
- Click vào **Server log** để xem access logs

---

## 🌍 BƯỚC 9: TRỎ DOMAIN RIÊNG (Optional - Cần Upgrade)

### 1. Upgrade tài khoản
- Vào **Account** → **Upgrade**
- Chọn gói **Hacker ($5/month)**
- Thanh toán

### 2. Thêm domain trong PythonAnywhere
1. Vào **Web** tab
2. Click **Add a new web app**
3. Chọn **Use your own domain name**
4. Nhập: `yourdomain.com`
5. Chọn Python 3.10 manual configuration
6. Setup giống như trên

### 3. Cấu hình DNS tại nhà cung cấp domain

Thêm CNAME record:
```
Type: CNAME
Name: www
Value: yourusername.pythonanywhere.com
TTL: 3600
```

Thêm A record (nếu muốn dùng domain không www):
```
Type: A
Name: @
Value: [IP của PythonAnywhere - xem trong Web tab]
TTL: 3600
```

### 4. Setup SSL (HTTPS)
1. Vào **Web** tab
2. Trong phần **Security**, click **Force HTTPS**
3. PythonAnywhere tự động cài SSL miễn phí

Đợi 5-30 phút để DNS propagate, sau đó truy cập `https://yourdomain.com`

---

## 🔄 BƯỚC 10: CẬP NHẬT CODE SAU NÀY

### Phương án A: Dùng Git (Khuyên dùng)
```bash
# SSH vào Bash console
cd ~/wedbanhang
git pull origin main

# Cài lại dependencies nếu có thay đổi
source venv/bin/activate
pip install -r requirements.txt

# Reload web app
# Vào Web tab → Click Reload
```

### Phương án B: Upload file trực tiếp
1. Vào **Files** tab
2. Upload file đã sửa
3. Overwrite file cũ
4. Vào **Web** tab → **Reload**

### Script tự động (lưu thành update.sh)
```bash
#!/bin/bash
cd ~/wedbanhang
git pull origin main
source venv/bin/activate
pip install -r requirements.txt --upgrade
# Tự động reload bằng PA API
# curl -X POST -H "Authorization: Token YOUR_API_TOKEN" https://www.pythonanywhere.com/api/v0/user/yourusername/webapps/yourusername.pythonanywhere.com/reload/
echo "✅ Updated! Don't forget to Reload in Web tab"
```

---

## 📊 BƯỚC 11: MONITORING & MAINTENANCE

### 1. Xem logs
```bash
# Error log
tail -f /var/log/yourusername.pythonanywhere.com.error.log

# Server log
tail -f /var/log/yourusername.pythonanywhere.com.server.log
```

Hoặc xem trực tiếp trong **Web** tab → **Log files**

### 2. Backup database
```bash
# Tạo backup thủ công
cd ~/wedbanhang
cp shop.db backups/shop_$(date +%Y%m%d).db

# Hoặc download về máy
# Vào Files tab → Click vào shop.db → Download
```

### 3. Setup scheduled task (cần Hacker plan)
Vào **Tasks** tab, tạo scheduled task:
```bash
# Chạy mỗi ngày lúc 2AM
cd /home/yourusername/wedbanhang && cp shop.db backups/shop_$(date +\%Y\%m\%d).db
```

### 4. Monitor uptime
- Dùng UptimeRobot (free): https://uptimerobot.com
- Thêm monitor cho `https://yourusername.pythonanywhere.com`
- Nhận thông báo qua email nếu website down

---

## 🆘 XỬ LÝ LỖI THƯỜNG GẶP

### ❌ Lỗi: "Something went wrong :("

**Nguyên nhân:** Lỗi trong code hoặc WSGI config

**Cách sửa:**
1. Vào **Web** tab → Click **Error log**
2. Xem lỗi cụ thể
3. Sửa code hoặc WSGI file
4. **Reload** web app

### ❌ Lỗi: "ImportError: No module named 'app'"

**Nguyên nhân:** WSGI file không tìm thấy app.py

**Cách sửa:**
1. Kiểm tra đường dẫn trong WSGI file
2. Đảm bảo `project_home = '/home/yourusername/wedbanhang'` đúng
3. Kiểm tra file app.py có tồn tại: `ls ~/wedbanhang/app.py`

### ❌ Static files không load (CSS, JS, ảnh)

**Nguyên nhân:** Chưa cấu hình Static files mapping

**Cách sửa:**
1. Vào **Web** tab
2. Phần **Static files**, thêm:
   - URL: `/static/`
   - Directory: `/home/yourusername/wedbanhang/static`
3. **Reload**

### ❌ Database locked

**Nguyên nhân:** Nhiều process truy cập database

**Cách sửa:**
```bash
cd ~/wedbanhang
chmod 664 shop.db
# Reload web app
```

### ❌ "Error code: reload_not_ready"

**Nguyên nhân:** Reload quá nhanh liên tiếp

**Cách sửa:** Đợi 5 giây rồi reload lại

### ❌ 502 Bad Gateway

**Nguyên nhân:** WSGI file lỗi cú pháp

**Cách sửa:**
1. Kiểm tra syntax WSGI file
2. Xem error log
3. Fix và reload

---

## 📈 TỐI ƯU HIỆU NĂNG

### 1. Enable caching
Thêm vào `app.py`:
```python
from flask_caching import Cache

cache = Cache(app, config={
    'CACHE_TYPE': 'simple',
    'CACHE_DEFAULT_TIMEOUT': 300
})
```

### 2. Compress responses
Thêm vào `app.py`:
```python
from flask_compress import Compress
Compress(app)
```

### 3. Optimize database
```bash
cd ~/wedbanhang
source venv/bin/activate
python
```

```python
import sqlite3
conn = sqlite3.connect('shop.db')
conn.execute('VACUUM')
conn.execute('ANALYZE')
conn.close()
```

### 4. Minify static files
- Minify CSS: https://cssminifier.com
- Minify JS: https://javascript-minifier.com
- Upload các file minified lên

---

## 🎉 HOÀN TẤT!

### Checklist cuối cùng:
- ✅ Website truy cập được: `https://yourusername.pythonanywhere.com`
- ✅ HTTPS hoạt động (khóa xanh)
- ✅ Tất cả trang load không lỗi
- ✅ Đăng ký/đăng nhập hoạt động
- ✅ Đặt hàng test thành công
- ✅ Admin panel truy cập được
- ✅ Upload ảnh hoạt động
- ✅ Không có lỗi trong error log

### Next steps:
1. **Share link với người khác**
2. **Monitor website thường xuyên**
3. **Backup database định kỳ**
4. **Update code khi cần**

### Thông tin quan trọng:
- **URL Website:** `https://yourusername.pythonanywhere.com`
- **Admin URL:** `https://yourusername.pythonanywhere.com/admin`
- **Error Log:** Web tab → Error log
- **Files Manager:** Files tab

---

## 💡 TIPS & TRICKS

### 1. Quick reload (dùng API)
Tạo file `reload.py`:
```python
import requests

url = "https://www.pythonanywhere.com/api/v0/user/yourusername/webapps/yourusername.pythonanywhere.com/reload/"
headers = {"Authorization": f"Token YOUR_API_TOKEN"}
response = requests.post(url, headers=headers)
print(f"Reload status: {response.status_code}")
```

Lấy API token: Account → API token

### 2. SSH shortcut
Tạo alias trong PowerShell:
```powershell
# Thêm vào $PROFILE
function pa { 
    Start-Process "https://www.pythonanywhere.com/user/yourusername/consoles/"
}
```

### 3. Auto backup to cloud
Upload backup lên Google Drive, Dropbox hoặc GitHub

### 4. Custom error pages
Tạo file `templates/errors/404.html`, `500.html`

---

## 📞 HỖ TRỢ

### PythonAnywhere Support
- Forum: https://www.pythonanywhere.com/forums/
- Help: help@pythonanywhere.com
- Docs: https://help.pythonanywhere.com/

### Community
- Stack Overflow tag: [pythonanywhere]
- Reddit: r/pythonanywhere

---

**🎊 Chúc mừng! Website của bạn đã online!**

Share link với bạn bè: `https://yourusername.pythonanywhere.com` 🚀
