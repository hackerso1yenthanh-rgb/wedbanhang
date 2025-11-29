import sqlite3

# Kết nối database
conn = sqlite3.connect('shop.db')
cursor = conn.cursor()

# Tạo bảng section_settings
cursor.execute('''
CREATE TABLE IF NOT EXISTS section_settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    section_key TEXT UNIQUE NOT NULL,
    section_title TEXT NOT NULL,
    section_color TEXT DEFAULT '#0984e3',
    filter_tags TEXT,
    display_order INTEGER DEFAULT 0,
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

# Thêm dữ liệu mặc định cho 3 section
sections = [
    ('pc_section', 'PC bán chạy', '#0984e3', 'Tất cả,PC I3,PC I5,PC I7,PC I9,PC R5,PC R7,PC R9', 1),
    ('laptop_section', 'Laptop gaming bán chạy', '#00b894', 'Tất cả,MSI,ASUS,ACER,Lenovo,HP,GIGABYTE,DELL', 2),
    ('monitor_section', 'Màn hình chính hãng', '#e17055', 'Tất cả,LG,ASUS,ViewSonic,Dell,MSI,Samsung,AOC,Acer', 3)
]

for section in sections:
    cursor.execute('''
        INSERT OR REPLACE INTO section_settings 
        (section_key, section_title, section_color, filter_tags, display_order)
        VALUES (?, ?, ?, ?, ?)
    ''', section)

conn.commit()
conn.close()

print("✅ Đã tạo bảng section_settings và thêm dữ liệu mặc định!")
print("Chạy server để sử dụng chức năng quản lý trong admin.")
