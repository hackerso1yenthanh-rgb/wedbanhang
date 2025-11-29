# 🚀 HƯỚNG DẪN DEPLOY WEBSITE LÊN MIỀN (DOMAIN)

## 📋 BƯỚC CHUẨN BỊ

### 1. Bạn cần có:
- ✅ Tên miền (domain) đã mua - VD: `example.com`
- ✅ Server/Hosting (chọn 1 trong các loại sau):
  - **Shared Hosting** có hỗ trợ Python (Hostinger, A2 Hosting...)
  - **VPS** (DigitalOcean, Vultr, AWS EC2...)
  - **PythonAnywhere** (miễn phí cho học tập)

### 2. Kiểm tra code
```bash
# Chạy test local trước
cd C:\Users\Admin\Desktop\wedbanhang
.venv\Scripts\activate
python app.py
```

---

## 🎯 PHƯƠNG ÁN 1: PYTHONANYWHERE (DỄ NHẤT - MIỄN PHÍ)

### Bước 1: Tạo tài khoản
1. Truy cập: https://www.pythonanywhere.com
2. Đăng ký tài khoản miễn phí
3. Xác nhận email

### Bước 2: Upload code
**Cách 1: Dùng GitHub (Khuyên dùng)**
```bash
# Trên máy local, push code lên GitHub
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/username/wedbanhang.git
git push -u origin main
```

Trên PythonAnywhere:
```bash
# Vào Consoles → Bash
git clone https://github.com/username/wedbanhang.git
cd wedbanhang
```

**Cách 2: Upload trực tiếp**
- Vào **Files** → Upload từng file/folder
- Hoặc dùng **Upload a zip file**

### Bước 3: Cài đặt dependencies
```bash
# Trong Bash console
cd wedbanhang
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Bước 4: Cấu hình Web App
1. Vào **Web** → **Add a new web app**
2. Chọn **Manual configuration** → **Python 3.10**
3. Trong phần **Code**:
   - **Source code**: `/home/yourusername/wedbanhang`
   - **Working directory**: `/home/yourusername/wedbanhang`
   - **WSGI configuration file**: Click để edit

### Bước 5: Sửa file WSGI
```python
# /var/www/yourusername_pythonanywhere_com_wsgi.py
import sys
import os

# Đường dẫn đến project
project_home = '/home/yourusername/wedbanhang'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Load environment variables
from dotenv import load_dotenv
project_folder = os.path.expanduser(project_home)
load_dotenv(os.path.join(project_folder, '.env'))

# Import Flask app
from app import app as application
```

### Bước 6: Cấu hình Static Files
Trong **Web** tab → **Static files**:
- URL: `/static/`
- Directory: `/home/yourusername/wedbanhang/static`

### Bước 7: Tạo file .env
```bash
# Trong Bash console
cd wedbanhang
nano .env
```

Nội dung:
```env
SECRET_KEY=your-very-long-random-secret-key-here
FLASK_ENV=production
DATABASE_PATH=shop.db

# OAuth (nếu dùng)
GOOGLE_CLIENT_ID=your_client_id
GOOGLE_CLIENT_SECRET=your_secret
FACEBOOK_CLIENT_ID=your_fb_id
FACEBOOK_CLIENT_SECRET=your_fb_secret
```

### Bước 8: Khởi tạo database
```bash
cd wedbanhang
source venv/bin/activate
python -c "from app import init_db; init_db()"
```

### Bước 9: Reload website
- Vào **Web** tab → Click nút **Reload yourusername.pythonanywhere.com**
- Truy cập: `https://yourusername.pythonanywhere.com`

### Bước 10: Trỏ domain (nếu có)
**Lưu ý:** PythonAnywhere free không hỗ trợ custom domain. Cần upgrade lên $5/tháng.

Nếu đã upgrade:
1. Vào **Web** → Thêm domain của bạn
2. Tại nhà cung cấp domain, thêm CNAME record:
   - Name: `www`
   - Value: `yourusername.pythonanywhere.com`

---

## 🎯 PHƯƠNG ÁN 2: SHARED HOSTING (cPanel)

### Bước 1: Upload code
1. Nén project:
```powershell
# Trên Windows
Compress-Archive -Path C:\Users\Admin\Desktop\wedbanhang\* -DestinationPath wedbanhang.zip
```

2. Login cPanel → **File Manager**
3. Upload `wedbanhang.zip` vào `public_html`
4. Giải nén

### Bước 2: Setup Python App
1. Vào **Setup Python App**
2. Điền thông tin:
   - Python version: **3.9** trở lên
   - App root: `public_html/wedbanhang`
   - App URL: `/` (hoặc subdomain)
   - App startup file: `app.py`
   - App entry point: `app`

### Bước 3: Cài dependencies
```bash
# Trong Terminal của cPanel
cd public_html/wedbanhang
source /home/username/virtualenv/public_html/wedbanhang/3.9/bin/activate
pip install -r requirements.txt
```

### Bước 4: Cấu hình environment
Tạo file `.env`:
```bash
nano .env
```

```env
SECRET_KEY=your-secret-key
FLASK_ENV=production
```

### Bước 5: Init database
```bash
python -c "from app import init_db; init_db()"
```

### Bước 6: Restart
- Vào **Setup Python App** → Click **Restart**
- Truy cập domain của bạn

---

## 🎯 PHƯƠNG ÁN 3: VPS (Ubuntu) - CHUYÊN NGHIỆP

### Bước 1: Kết nối VPS
```bash
# Từ PowerShell
ssh root@your-server-ip
```

### Bước 2: Cài đặt môi trường
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Cài Python và tools
sudo apt install python3 python3-pip python3-venv nginx supervisor -y

# Cài Git
sudo apt install git -y
```

### Bước 3: Tạo user riêng
```bash
# Tạo user để chạy app (bảo mật hơn)
sudo adduser webuser
sudo usermod -aG sudo webuser
su - webuser
```

### Bước 4: Clone code
```bash
cd /home/webuser
git clone https://github.com/username/wedbanhang.git
cd wedbanhang

# Hoặc upload bằng SCP từ Windows:
# scp -r C:\Users\Admin\Desktop\wedbanhang root@server-ip:/home/webuser/
```

### Bước 5: Setup virtual environment
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn
```

### Bước 6: Tạo file .env
```bash
nano .env
```

```env
SECRET_KEY=your-very-secure-secret-key
FLASK_ENV=production
DATABASE_PATH=/home/webuser/wedbanhang/shop.db
```

### Bước 7: Init database
```bash
python -c "from app import init_db; init_db()"
chmod 664 shop.db
```

### Bước 8: Cấu hình Gunicorn với Supervisor
```bash
sudo nano /etc/supervisor/conf.d/wedbanhang.conf
```

```ini
[program:wedbanhang]
directory=/home/webuser/wedbanhang
command=/home/webuser/wedbanhang/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 app:app
user=webuser
autostart=true
autorestart=true
stderr_logfile=/var/log/wedbanhang/err.log
stdout_logfile=/var/log/wedbanhang/out.log
environment=PATH="/home/webuser/wedbanhang/venv/bin"
```

```bash
# Tạo thư mục logs
sudo mkdir -p /var/log/wedbanhang
sudo chown webuser:webuser /var/log/wedbanhang

# Khởi động
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start wedbanhang
sudo supervisorctl status wedbanhang
```

### Bước 9: Cấu hình Nginx
```bash
sudo nano /etc/nginx/sites-available/wedbanhang
```

```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    # Redirect to HTTPS (sẽ cài sau)
    # return 301 https://$server_name$request_uri;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /home/webuser/wedbanhang/static;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    client_max_body_size 16M;
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/wedbanhang /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Bước 10: Trỏ domain
Tại nhà cung cấp domain (GoDaddy, Namecheap...):

**DNS Records:**
| Type | Name | Value | TTL |
|------|------|-------|-----|
| A | @ | your-server-ip | 3600 |
| A | www | your-server-ip | 3600 |

Chờ 5-30 phút để DNS propagate.

### Bước 11: Cài SSL (HTTPS) - QUAN TRỌNG
```bash
# Cài Certbot
sudo apt install certbot python3-certbot-nginx -y

# Lấy SSL certificate (TỰ ĐỘNG)
sudo certbot --nginx -d your-domain.com -d www.your-domain.com

# Chọn: Redirect HTTP to HTTPS (option 2)

# Test auto-renewal
sudo certbot renew --dry-run
```

### Bước 12: Firewall
```bash
# Mở port cần thiết
sudo ufw allow 'Nginx Full'
sudo ufw allow OpenSSH
sudo ufw enable
sudo ufw status
```

---

## 🔐 BẢO MẬT PRODUCTION

### 1. Đổi SECRET_KEY
```bash
# Tạo secret key ngẫu nhiên
python -c "import secrets; print(secrets.token_hex(32))"

# Copy và paste vào .env
```

### 2. Tắt DEBUG mode
File `.env`:
```env
FLASK_ENV=production
DEBUG=False
```

### 3. Đổi mật khẩu admin mặc định
```bash
python
>>> from werkzeug.security import generate_password_hash
>>> print(generate_password_hash('MatKhauMoiManh123!'))
```

Sau đó update trong database hoặc tạo admin mới.

### 4. Backup định kỳ
```bash
# Tạo script backup
sudo nano /usr/local/bin/backup-wedbanhang.sh
```

```bash
#!/bin/bash
BACKUP_DIR="/home/webuser/backups"
mkdir -p $BACKUP_DIR
cd /home/webuser/wedbanhang
tar -czf $BACKUP_DIR/wedbanhang-$(date +%Y%m%d-%H%M%S).tar.gz .
# Giữ 7 backup gần nhất
find $BACKUP_DIR -name "wedbanhang-*.tar.gz" -mtime +7 -delete
```

```bash
sudo chmod +x /usr/local/bin/backup-wedbanhang.sh

# Thêm vào crontab
sudo crontab -e
# Thêm dòng: 0 2 * * * /usr/local/bin/backup-wedbanhang.sh
```

---

## 📊 KIỂM TRA SAU KHI DEPLOY

### Checklist:
- [ ] Website truy cập được: `https://your-domain.com`
- [ ] HTTPS hoạt động (có khóa xanh)
- [ ] Trang chủ hiển thị đúng
- [ ] Đăng ký/đăng nhập hoạt động
- [ ] Thêm sản phẩm vào giỏ hàng
- [ ] Checkout test
- [ ] Admin panel: `https://your-domain.com/admin`
- [ ] Upload ảnh sản phẩm
- [ ] Tốc độ tải trang < 3 giây

### Công cụ test:
- Google PageSpeed Insights: https://pagespeed.web.dev/
- SSL Test: https://www.ssllabs.com/ssltest/
- GTmetrix: https://gtmetrix.com/

---

## 🆘 XỬ LÝ LỖI THƯỜNG GẶP

### Lỗi 502 Bad Gateway
```bash
# Kiểm tra Gunicorn
sudo supervisorctl status wedbanhang
sudo supervisorctl restart wedbanhang

# Xem logs
tail -f /var/log/wedbanhang/err.log
```

### Lỗi 500 Internal Server Error
```bash
# Xem logs chi tiết
tail -f /var/log/wedbanhang/err.log
tail -f /var/log/nginx/error.log

# Kiểm tra permissions
sudo chown -R webuser:webuser /home/webuser/wedbanhang
chmod 664 shop.db
```

### Static files không load
```bash
# Kiểm tra Nginx config
sudo nginx -t

# Reload Nginx
sudo systemctl reload nginx

# Kiểm tra permissions
chmod -R 755 /home/webuser/wedbanhang/static
```

### Database locked
```bash
# Kiểm tra permissions
ls -la shop.db
chmod 664 shop.db
sudo chown webuser:webuser shop.db

# Restart app
sudo supervisorctl restart wedbanhang
```

### Domain không trỏ về server
```bash
# Kiểm tra DNS
nslookup your-domain.com
dig your-domain.com

# Đợi DNS propagate (5-30 phút)
```

---

## 📞 HỖ TRỢ THÊM

### Các hosting khuyên dùng cho Flask:
1. **PythonAnywhere** - $5/tháng - Dễ nhất
2. **DigitalOcean** - $4-6/tháng - Linh hoạt
3. **Heroku** - Free/Paid - Deploy nhanh
4. **AWS Lightsail** - $3.5/tháng - Mạnh mẽ

### Resources:
- Flask deployment: https://flask.palletsprojects.com/en/latest/deploying/
- Nginx docs: https://nginx.org/en/docs/
- Let's Encrypt: https://letsencrypt.org/

---

**CHÚC BẠN DEPLOY THÀNH CÔNG! 🎉**

Nếu gặp vấn đề, hãy check logs và Google lỗi cụ thể.
