"""
Script nâng cấp database: thêm bảng product_images và sửa lỗi
"""
import sqlite3

conn = sqlite3.connect('shop.db')
cursor = conn.cursor()

# Tạo bảng product_images để lưu nhiều ảnh
cursor.execute('''
CREATE TABLE IF NOT EXISTS product_images (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    image_url TEXT NOT NULL,
    is_primary INTEGER DEFAULT 0,
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
)
''')

# Copy ảnh hiện tại từ bảng products sang product_images
cursor.execute('''
INSERT INTO product_images (product_id, image_url, is_primary, display_order)
SELECT id, image, 1, 0 
FROM products 
WHERE id NOT IN (SELECT product_id FROM product_images)
AND image IS NOT NULL AND image != ''
''')

conn.commit()
print(f"✅ Đã tạo bảng product_images và migrate {cursor.rowcount} ảnh")

# Kiểm tra dữ liệu
cursor.execute("SELECT COUNT(*) FROM product_images")
print(f"📊 Tổng số ảnh trong database: {cursor.fetchone()[0]}")

conn.close()
print("✅ Hoàn tất nâng cấp database!")
