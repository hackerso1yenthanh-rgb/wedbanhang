# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect('shop.db')
cursor = conn.cursor()

# Tạo bảng homepage_categories (danh mục hiển thị trang chủ)
cursor.execute('''
    CREATE TABLE IF NOT EXISTS homepage_categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(100) NOT NULL,
        icon VARCHAR(100) NOT NULL,
        image_url VARCHAR(255),
        link_url VARCHAR(255),
        display_order INTEGER DEFAULT 0,
        is_active BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')

# Thêm dữ liệu mẫu từ ảnh người dùng gửi
categories_data = [
    ('Laptop', 'fas fa-laptop', 'laptop.jpg', '/products?category=Laptop', 1, 1),
    ('PC', 'fas fa-desktop', 'pc.jpg', '/products?category=PC', 2, 1),
    ('Màn hình', 'fas fa-tv', 'screen.jpg', '/products?category=Màn hình', 3, 1),
    ('Mainboard', 'fas fa-microchip', 'mainboard.jpg', '/products?category=Mainboard', 4, 1),
    ('CPU', 'fas fa-memory', 'cpu.jpg', '/products?category=CPU', 5, 1),
    ('VGA', 'fas fa-hdd', 'vga.jpg', '/products?category=VGA', 6, 1),
    ('RAM', 'fas fa-memory', 'ram.jpg', '/products?category=RAM', 7, 1),
    ('Ổ cứng', 'fas fa-save', 'storage.jpg', '/products?category=Ổ cứng', 8, 1),
    ('Case', 'fas fa-box', 'case.jpg', '/products?category=Case', 9, 1),
    ('Tản nhiệt', 'fas fa-fan', 'cooling.jpg', '/products?category=Tản nhiệt', 10, 1),
    ('Nguồn', 'fas fa-plug', 'psu.jpg', '/products?category=Nguồn', 11, 1),
    ('Bàn phím', 'fas fa-keyboard', 'keyboard.jpg', '/products?category=Bàn phím', 12, 1),
    ('Chuột', 'fas fa-mouse', 'mouse.jpg', '/products?category=Chuột', 13, 1),
    ('Ghế', 'fas fa-chair', 'chair.jpg', '/products?category=Ghế', 14, 1),
    ('Tai nghe', 'fas fa-headphones', 'headphone.jpg', '/products?category=Tai nghe', 15, 1),
    ('Loa', 'fas fa-volume-up', 'speaker.jpg', '/products?category=Loa', 16, 1),
    ('Console', 'fas fa-gamepad', 'console.jpg', '/products?category=Console', 17, 1),
    ('Phụ kiện', 'fas fa-plug', 'accessories.jpg', '/products?category=Phụ kiện', 18, 1),
    ('Thiết bị VP', 'fas fa-briefcase', 'office.jpg', '/products?category=Thiết bị VP', 19, 1),
    ('Sạc DP', 'fas fa-battery-full', 'charger.jpg', '/products?category=Sạc DP', 20, 1),
]

# Xóa dữ liệu cũ nếu có
cursor.execute('DELETE FROM homepage_categories')

# Thêm dữ liệu mới
cursor.executemany('''
    INSERT INTO homepage_categories (name, icon, image_url, link_url, display_order, is_active)
    VALUES (?, ?, ?, ?, ?, ?)
''', categories_data)

conn.commit()
conn.close()

print("✅ Đã tạo bảng homepage_categories và thêm dữ liệu mẫu!")
print(f"📊 Tổng số danh mục: {len(categories_data)}")
