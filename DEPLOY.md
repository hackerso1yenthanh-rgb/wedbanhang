# Hướng Dẫn Deploy Lên Server/Miền

## ✅ CHECKLIST TRƯỚC KHI DEPLOY

### 1. Chuẩn Bị Files
- [x] Code Python không có lỗi syntax
- [x] Database integrity OK
- [x] Templates hoàn chỉnh
- [x] Static files (CSS, JS, images) đầy đủ
- [x] Requirements.txt cập nhật

### 2. Bảo Mật
- [ ] Đổi SECRET_KEY trong config.py
- [ ] Tắt DEBUG mode (set FLASK_ENV=production)
- [ ] Cấu hình HTTPS
- [ ] Backup database

### 3. Server Requirements
- Python 3.8+
- Nginx hoặc Apache (web server)
- Gunicorn hoặc uWSGI (WSGI server)

---

## 📦 DEPLOY VỚI SHARED HOSTING (cPanel)

### Bước 1: Upload Files
```bash
# Nén toàn bộ project
zip -r wedbanhang.zip . -x "*.git*" -x "*__pycache__*" -x "*.venv*"

# Upload lên server qua FTP/cPanel File Manager
# Giải nén tại thư mục web root (public_html)
```

### Bước 2: Setup Python App (cPanel)
1. Vào **Setup Python App**
2. Chọn Python version: **3.9+**
3. App root: `/home/username/public_html/wedbanhang`
4. App URL: `yourdomain.com` hoặc subdomain
5. Entry point: `app:app`
6. Click **Setup**

### Bước 3: Cài Dependencies
```bash
# Trong Terminal của cPanel
cd ~/public_html/wedbanhang
source /home/username/virtualenv/public_html/wedbanhang/3.9/bin/activate
pip install -r requirements.txt
```

### Bước 4: Cấu Hình .htaccess
```apache
# public_html/.htaccess
RewriteEngine On
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule ^(.*)$ wedbanhang/app.py/$1 [L]
```

### Bước 5: Restart App
- Vào **Setup Python App** → Click **Restart**

---

## 🚀 DEPLOY VỚI VPS (Ubuntu/CentOS)

### Bước 1: Cài Đặt Cơ Bản
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Cài Python và pip
sudo apt install python3 python3-pip python3-venv -y

# Cài Nginx
sudo apt install nginx -y

# Cài Supervisor (quản lý process)
sudo apt install supervisor -y
```

### Bước 2: Upload Code
```bash
# Tạo thư mục
sudo mkdir -p /var/www/wedbanhang
sudo chown $USER:$USER /var/www/wedbanhang

# Upload code (dùng Git hoặc SCP)
cd /var/www/wedbanhang
git clone your-repo-url .
# Hoặc dùng SCP từ máy local:
# scp -r /path/to/wedbanhang user@server:/var/www/
```

### Bước 3: Setup Virtual Environment
```bash
cd /var/www/wedbanhang
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn  # WSGI server
```

### Bước 4: Cấu Hình Gunicorn
```bash
# Tạo file /etc/supervisor/conf.d/wedbanhang.conf
sudo nano /etc/supervisor/conf.d/wedbanhang.conf
```

Nội dung:
```ini
[program:wedbanhang]
directory=/var/www/wedbanhang
command=/var/www/wedbanhang/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 app:app
user=www-data
autostart=true
autorestart=true
stderr_logfile=/var/log/wedbanhang/err.log
stdout_logfile=/var/log/wedbanhang/out.log
```

```bash
# Tạo thư mục logs
sudo mkdir -p /var/log/wedbanhang
sudo chown www-data:www-data /var/log/wedbanhang

# Reload supervisor
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start wedbanhang
```

### Bước 5: Cấu Hình Nginx
```bash
sudo nano /etc/nginx/sites-available/wedbanhang
```

Nội dung:
```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /var/www/wedbanhang/static;
        expires 30d;
    }

    client_max_body_size 10M;
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/wedbanhang /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Bước 6: Cài SSL (HTTPS)
```bash
# Cài Certbot
sudo apt install certbot python3-certbot-nginx -y

# Lấy SSL certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal
sudo certbot renew --dry-run
```

---

## 🔧 CẤU HÌNH PRODUCTION

### 1. Đổi SECRET_KEY
```python
# config.py
SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-very-secure-secret-key-here'
```

### 2. Tắt DEBUG
```python
# config.py hoặc .env
FLASK_ENV=production
DEBUG=False
```

### 3. Cấu Hình Database
```bash
# Backup database trước
cp shop.db shop.db.backup

# Set quyền
chmod 664 shop.db
chown www-data:www-data shop.db
```

---

## 📊 MONITORING & MAINTENANCE

### Kiểm Tra Logs
```bash
# Supervisor logs
tail -f /var/log/wedbanhang/out.log
tail -f /var/log/wedbanhang/err.log

# Nginx logs
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log
```

### Restart Services
```bash
# Restart app
sudo supervisorctl restart wedbanhang

# Restart Nginx
sudo systemctl restart nginx
```

### Backup Database
```bash
# Crontab để backup hàng ngày
0 2 * * * cp /var/www/wedbanhang/shop.db /var/backups/shop_$(date +\%Y\%m\%d).db
```

---

## ✅ CHECKLIST SAU KHI DEPLOY

- [ ] Website truy cập được qua domain
- [ ] HTTPS hoạt động (khóa xanh)
- [ ] Tất cả trang load không lỗi
- [ ] Upload ảnh hoạt động
- [ ] Đặt hàng test thành công
- [ ] Admin panel truy cập được
- [ ] Email notifications hoạt động (nếu có)
- [ ] Performance tốt (load time < 3s)

---

## 🆘 TROUBLESHOOTING

### Lỗi 502 Bad Gateway
- Kiểm tra Gunicorn có chạy: `sudo supervisorctl status`
- Xem logs: `tail -f /var/log/wedbanhang/err.log`

### Lỗi Permission Denied
- Set quyền: `sudo chown -R www-data:www-data /var/www/wedbanhang`
- Database: `chmod 664 shop.db`

### Static Files Không Load
- Kiểm tra Nginx config: `sudo nginx -t`
- Clear browser cache
- Check quyền folder: `chmod 755 static/`

---

**DỰ ÁN ĐÃ SẴN SÀNG ĐỂ DEPLOY! 🚀**
