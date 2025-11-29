import sqlite3

# Thêm các cột mới cho bảng users
conn = sqlite3.connect('shop.db')
cursor = conn.cursor()

# Kiểm tra và thêm các cột mới nếu chưa có
columns_to_add = [
    ('full_name', 'TEXT'),
    ('phone', 'TEXT'),
    ('address', 'TEXT'),
    ('avatar', 'TEXT'),
    ('birthday', 'DATE'),
    ('gender', 'TEXT')
]

for column_name, column_type in columns_to_add:
    try:
        cursor.execute(f"ALTER TABLE users ADD COLUMN {column_name} {column_type}")
        print(f"✓ Đã thêm cột {column_name}")
    except sqlite3.OperationalError:
        print(f"- Cột {column_name} đã tồn tại")

conn.commit()
conn.close()
print("\n✓ Hoàn thành cập nhật cấu trúc bảng users!")
