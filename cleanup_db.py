"""
Script dọn dẹp database - Xóa bảng payment_methods cũ
"""
import sqlite3
import os

print("=" * 60)
print("DỌN DẸP DATABASE")
print("=" * 60)

# Backup trước khi xóa
print("\n[1] Backup database...")
import shutil
shutil.copy2('shop.db', 'shop.db.backup')
print("  ✓ Đã backup: shop.db.backup")

# Kết nối database
conn = sqlite3.connect('shop.db')
cursor = conn.cursor()

# Kiểm tra bảng payment_methods
print("\n[2] Kiểm tra bảng payment_methods...")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='payment_methods'")
if cursor.fetchone():
    print("  ✓ Bảng payment_methods tồn tại")
    
    # Kiểm tra xem có dữ liệu không
    cursor.execute("SELECT COUNT(*) FROM payment_methods")
    count = cursor.fetchone()[0]
    print(f"  ℹ Số records: {count}")
    
    if count > 0:
        print("\n  ⚠️ Bảng có dữ liệu. Hiển thị:")
        cursor.execute("SELECT * FROM payment_methods LIMIT 5")
        rows = cursor.fetchall()
        for row in rows:
            print(f"    - {row}")
    
    # Xóa bảng
    print("\n[3] Xóa bảng payment_methods...")
    cursor.execute("DROP TABLE payment_methods")
    conn.commit()
    print("  ✓ Đã xóa bảng payment_methods")
else:
    print("  ℹ Bảng payment_methods không tồn tại")

# Verify
print("\n[4] Kiểm tra lại...")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = cursor.fetchall()
print(f"  ✓ Tổng số bảng: {len(tables)}")
print("  Danh sách bảng:")
for table in tables:
    print(f"    - {table[0]}")

# Kiểm tra payment_settings
print("\n[5] Kiểm tra payment_settings...")
cursor.execute("SELECT COUNT(*) FROM payment_settings")
count = cursor.fetchone()[0]
print(f"  ✓ Bảng payment_settings: {count} phương thức")

cursor.execute("SELECT id, payment_method, is_enabled FROM payment_settings")
methods = cursor.fetchall()
for m in methods:
    status = "✓ Enabled" if m[2] else "✗ Disabled"
    print(f"    {status} - {m[1]}")

conn.close()

print("\n" + "=" * 60)
print("HOÀN TẤT DỌN DẸP!")
print("=" * 60)
print("""
✅ Đã xóa bảng payment_methods cũ
✅ Database đã sạch
✅ Backup lưu tại: shop.db.backup

Website giờ hoàn toàn sạch sẽ!
""")
