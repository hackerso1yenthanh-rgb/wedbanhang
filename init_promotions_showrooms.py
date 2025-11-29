# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect('shop.db')
cursor = conn.cursor()

# Tạo bảng promotions (khuyến mãi)
cursor.execute('''
    CREATE TABLE IF NOT EXISTS promotions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title VARCHAR(200) NOT NULL,
        description TEXT,
        discount_percent INTEGER,
        conditions TEXT,
        is_active BOOLEAN DEFAULT 1,
        display_order INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')

# Tạo bảng showrooms
cursor.execute('''
    CREATE TABLE IF NOT EXISTS showrooms (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(200) NOT NULL,
        address TEXT NOT NULL,
        city VARCHAR(50) NOT NULL,
        phone VARCHAR(20),
        is_new BOOLEAN DEFAULT 0,
        display_order INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')

# Thêm dữ liệu mẫu cho promotions
promotions_data = [
    ('Giảm ngay 10%', 'khi mua Microsoft Office kèm laptop', 10, None, 1, 1),
    ('Ưu đãi 500.000đ', 'khi nâng cấp RAM với Laptop Gaming', 0, 'Nâng cấp RAM', 1, 2),
    ('Ưu đãi 50%', 'khi mua chuột Laptop Gaming (Tối đa 100.000đ)', 50, 'Mua kèm chuột', 1, 3),
]

cursor.executemany('''
    INSERT INTO promotions (title, description, discount_percent, conditions, is_active, display_order)
    VALUES (?, ?, ?, ?, ?, ?)
''', promotions_data)

# Thêm dữ liệu mẫu cho showrooms
showrooms_data = [
    ('78-80-82 Hoàng Hoa Thám', '78-80-82 Hoàng Hoa Thám, Phường Bảy Hiền, TP.HCM', 'HCM', '0901234567', 0, 1),
    ('905 Kha Vạn Cần', '905 Kha Vạn Cần, Phường Linh Tây, TP.HCM', 'HCM', '0901234568', 0, 2),
    ('1081-1083 Trần Hưng Đạo', '1081-1083 Trần Hưng Đạo, Phường An Đông, TP.HCM', 'HCM', '0901234569', 0, 3),
    ('63 Nguyễn Cửu Vân', '63 Nguyễn Cửu Vân, Phường Gia Bình, TP.HCM', 'HCM', '0901234570', 1, 4),
    ('162-164 Thái Hà', '162-164 Thái Hà, Phường Đống Đa, Hà Nội', 'HN', '0241234567', 0, 5),
]

cursor.executemany('''
    INSERT INTO showrooms (name, address, city, phone, is_new, display_order)
    VALUES (?, ?, ?, ?, ?, ?)
''', showrooms_data)

conn.commit()

# Kiểm tra kết quả
cursor.execute("SELECT COUNT(*) FROM promotions")
promo_count = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM showrooms")
showroom_count = cursor.fetchone()[0]

print(f"Da tao bang promotions voi {promo_count} khuyen mai")
print(f"Da tao bang showrooms voi {showroom_count} showroom")

conn.close()
