import sqlite3

# Thêm dữ liệu mẫu cho footer
conn = sqlite3.connect('shop.db')
cursor = conn.cursor()

# Xóa dữ liệu cũ nếu có
cursor.execute("DELETE FROM footer_settings")

# Dữ liệu footer
footer_data = [
    # Company Info
    ('company', 'Tên công ty', 'TechShop Vietnam', None, 'fas fa-building', 1, 1),
    ('company', 'Địa chỉ', '123 Nguyễn Huệ, Q.1, TP.HCM', None, 'fas fa-map-marker-alt', 2, 1),
    ('company', 'Hotline', '1900.0000', 'tel:19000000', 'fas fa-phone', 3, 1),  # Thay bằng hotline thật
    ('company', 'Email', 'support@techshop.vn', 'mailto:support@techshop.vn', 'fas fa-envelope', 4, 1),
    ('company', 'Giờ làm việc', 'T2-T7: 8:00 - 21:00, CN: 9:00 - 18:00', None, 'fas fa-clock', 5, 1),
    
    # Customer Support
    ('support', 'Chính sách bảo hành', '/chinh-sach-bao-hanh', None, 'fas fa-shield-alt', 1, 1),
    ('support', 'Chính sách đổi trả', '/chinh-sach-doi-tra', None, 'fas fa-exchange-alt', 2, 1),
    ('support', 'Chính sách vận chuyển', '/chinh-sach-van-chuyen', None, 'fas fa-shipping-fast', 3, 1),
    ('support', 'Phương thức thanh toán', '/phuong-thuc-thanh-toan', None, 'fas fa-credit-card', 4, 1),
    ('support', 'Hướng dẫn mua hàng', '/huong-dan-mua-hang', None, 'fas fa-question-circle', 5, 1),
    
    # About Us
    ('about', 'Giới thiệu TechShop', '/gioi-thieu', None, 'fas fa-info-circle', 1, 1),
    ('about', 'Tin tức & Khuyến mãi', '/tin-tuc', None, 'fas fa-newspaper', 2, 1),
    ('about', 'Tuyển dụng', '/tuyen-dung', None, 'fas fa-briefcase', 3, 1),
    ('about', 'Hệ thống cửa hàng', '/he-thong-cua-hang', None, 'fas fa-store', 4, 1),
    
    # Social Media
    ('social', 'Facebook', 'https://facebook.com/techshop', 'https://facebook.com/techshop', 'fab fa-facebook', 1, 1),
    ('social', 'Instagram', 'https://instagram.com/techshop', 'https://instagram.com/techshop', 'fab fa-instagram', 2, 1),
    ('social', 'YouTube', 'https://youtube.com/techshop', 'https://youtube.com/techshop', 'fab fa-youtube', 3, 1),
    ('social', 'TikTok', 'https://tiktok.com/@techshop', 'https://tiktok.com/@techshop', 'fab fa-tiktok', 4, 1),
    ('social', 'Zalo', '0123456789', 'https://zalo.me/0123456789', 'fas fa-comments', 5, 1),
    
    # Payment Methods
    ('payment', 'Visa/Mastercard', None, None, 'fab fa-cc-visa', 1, 1),
    ('payment', 'MoMo', None, None, 'fas fa-mobile-alt', 2, 1),
    ('payment', 'VNPay', None, None, 'fas fa-wallet', 3, 1),
    ('payment', 'Chuyển khoản', None, None, 'fas fa-university', 4, 1),
    ('payment', 'COD', None, None, 'fas fa-hand-holding-usd', 5, 1),
    
    # Business Info
    ('business', 'Giấy phép ĐKKD', 'Số: 0123456789 do Sở KH&ĐT TP.HCM cấp ngày 01/01/2020', None, 'fas fa-file-contract', 1, 1),
    ('business', 'Mã số thuế', '0123456789', None, 'fas fa-id-card', 2, 1),
]

# Thêm dữ liệu
cursor.executemany('''
    INSERT INTO footer_settings (section, title, content, link, icon, display_order, is_enabled)
    VALUES (?, ?, ?, ?, ?, ?, ?)
''', footer_data)

conn.commit()
conn.close()

print("✓ Đã thêm dữ liệu footer mẫu thành công!")
