# ✅ CHECKLIST DEPLOY WEBSITE

## 📋 TRƯỚC KHI DEPLOY

### 1. Code & Testing
- [ ] Code chạy không lỗi trên local: `python app.py`
- [ ] Test tất cả chức năng quan trọng
- [ ] Xóa code debug (print, console.log...)
- [ ] Đã commit toàn bộ code lên Git

### 2. Security
- [ ] Đổi SECRET_KEY trong .env thành key ngẫu nhiên
- [ ] Đặt FLASK_ENV=production
- [ ] Đặt DEBUG=False
- [ ] Đổi mật khẩu admin mặc định
- [ ] Kiểm tra không có credentials trong code

### 3. Files & Configuration
- [ ] File requirements.txt cập nhật đầy đủ
- [ ] File .env được tạo (copy từ .env.example)
- [ ] Database shop.db đã có dữ liệu mẫu
- [ ] Static files đầy đủ (CSS, JS, images)

### 4. Domain & Hosting
- [ ] Đã mua tên miền
- [ ] Đã có server/hosting
- [ ] DNS records đã được cấu hình

---

## 🚀 TRONG QUÁ TRÌNH DEPLOY

### Phase 1: Setup Server
- [ ] Cài đặt Python 3.8+
- [ ] Cài đặt pip, venv
- [ ] Cài đặt Nginx/Apache
- [ ] Cài đặt Supervisor (cho VPS)
- [ ] Tạo user riêng để chạy app

### Phase 2: Upload Code
- [ ] Clone/upload code lên server
- [ ] Tạo virtual environment
- [ ] Cài đặt dependencies: `pip install -r requirements.txt`
- [ ] Upload/tạo file .env
- [ ] Upload database shop.db

### Phase 3: Configuration
- [ ] Cấu hình Gunicorn (VPS)
- [ ] Cấu hình Supervisor (VPS)
- [ ] Cấu hình Nginx/Apache
- [ ] Cấu hình static files path
- [ ] Set permissions cho files

### Phase 4: Database
- [ ] Run init_db() hoặc upload database
- [ ] Set permissions: `chmod 664 shop.db`
- [ ] Kiểm tra database có dữ liệu

### Phase 5: SSL/HTTPS
- [ ] Cài đặt Certbot
- [ ] Lấy SSL certificate: `certbot --nginx`
- [ ] Kiểm tra auto-renewal
- [ ] Force HTTPS redirect

---

## ✅ SAU KHI DEPLOY

### Testing Website
- [ ] Truy cập domain: `https://yourdomain.com`
- [ ] Kiểm tra HTTPS hoạt động (có khóa xanh)
- [ ] Trang chủ hiển thị đúng
- [ ] Đăng ký tài khoản mới
- [ ] Đăng nhập
- [ ] Xem chi tiết sản phẩm
- [ ] Thêm vào giỏ hàng
- [ ] Checkout (đặt hàng test)
- [ ] Xem order history

### Admin Panel
- [ ] Đăng nhập admin: `https://yourdomain.com/admin`
- [ ] Thêm sản phẩm mới
- [ ] Upload ảnh sản phẩm
- [ ] Quản lý đơn hàng
- [ ] Quản lý user
- [ ] Cập nhật settings

### Performance & Security
- [ ] Tốc độ tải trang < 3 giây
- [ ] Test với PageSpeed Insights
- [ ] SSL Labs test: Grade A
- [ ] Test trên mobile
- [ ] Test trên nhiều trình duyệt

### Monitoring & Logs
- [ ] Kiểm tra logs không có lỗi
- [ ] Setup crontab backup tự động
- [ ] Setup monitoring (optional)
- [ ] Test restart app: `supervisorctl restart`

---

## 🔧 MAINTENANCE

### Hàng ngày
- [ ] Kiểm tra website hoạt động
- [ ] Xem logs có lỗi bất thường

### Hàng tuần
- [ ] Backup database thủ công
- [ ] Kiểm tra disk space
- [ ] Review error logs

### Hàng tháng
- [ ] Update dependencies: `pip install -U`
- [ ] Security updates: `apt update && apt upgrade`
- [ ] Review SSL certificate expiry
- [ ] Clean old backups
- [ ] Performance review

---

## 📊 METRICS CẦN THEO DÕI

### Performance
- Page load time: < 3s
- Time to First Byte: < 1s
- Total page size: < 2MB
- Number of requests: < 50

### Security
- SSL/TLS grade: A
- Security headers: Implemented
- HTTPS: Enabled
- Firewall: Active

### Uptime
- Target: 99.9% uptime
- Monitor: UptimeRobot hoặc Pingdom
- Response time: < 500ms

---

## 🆘 TROUBLESHOOTING GUIDE

### Website không truy cập được
1. Kiểm tra DNS: `nslookup yourdomain.com`
2. Kiểm tra Nginx: `sudo systemctl status nginx`
3. Kiểm tra app: `sudo supervisorctl status`

### Lỗi 502 Bad Gateway
1. Check Gunicorn: `supervisorctl status wedbanhang`
2. Xem logs: `tail -f /var/log/wedbanhang/err.log`
3. Restart: `supervisorctl restart wedbanhang`

### Lỗi 500 Internal Server Error
1. Xem logs chi tiết
2. Kiểm tra .env file
3. Kiểm tra database permissions

### Static files không load
1. Check Nginx config
2. Verify path đúng
3. Check file permissions

### Database locked
1. Stop all processes using DB
2. Check permissions: `ls -la shop.db`
3. Fix: `chmod 664 shop.db`

---

## 📞 CONTACTS

### Support Resources
- Flask docs: https://flask.palletsprojects.com
- Nginx docs: https://nginx.org/en/docs/
- Digital Ocean tutorials
- Stack Overflow

### Emergency Contacts
- Hosting support: [Your hosting provider]
- Domain registrar: [Your domain provider]
- Developer: [Your contact]

---

**✨ Chúc bạn deploy thành công!**

Sau khi hoàn thành checklist, website của bạn đã sẵn sàng phục vụ người dùng thực!
