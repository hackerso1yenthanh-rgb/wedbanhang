"""
Script kiểm tra các vấn đề trong website
"""

import os

print("=" * 60)
print("KIỂM TRA CÁC VẤN ĐỀ TRONG WEBSITE")
print("=" * 60)

issues = []

# 1. Kiểm tra file tĩnh
print("\n[1] Kiểm tra thư mục static...")
static_dirs = ['static/images', 'static/css', 'static/js']
for dir_path in static_dirs:
    if os.path.exists(dir_path):
        files = os.listdir(dir_path)
        print(f"  ✓ {dir_path}: {len(files)} files")
    else:
        issues.append(f"Thiếu thư mục: {dir_path}")
        print(f"  ✗ Thiếu: {dir_path}")

# 2. Kiểm tra templates quan trọng
print("\n[2] Kiểm tra templates...")
required_templates = [
    'templates/base.html',
    'templates/index.html',
    'templates/products.html',
    'templates/product_detail.html',
    'templates/cart.html',
    'templates/checkout.html',
    'templates/login.html',
    'templates/register.html',
    'templates/order_success.html',
    'templates/admin/base.html',
    'templates/admin/dashboard.html',
    'templates/admin/products.html',
    'templates/admin/orders.html',
    'templates/admin/payment_settings.html'
]

for template in required_templates:
    if os.path.exists(template):
        print(f"  ✓ {template}")
    else:
        issues.append(f"Thiếu template: {template}")
        print(f"  ✗ Thiếu: {template}")

# 3. Kiểm tra file Python
print("\n[3] Kiểm tra files Python...")
python_files = ['app.py', 'admin_routes.py', 'config.py', 'utils.py']
for py_file in python_files:
    if os.path.exists(py_file):
        size = os.path.getsize(py_file)
        print(f"  ✓ {py_file} ({size} bytes)")
    else:
        issues.append(f"Thiếu file: {py_file}")
        print(f"  ✗ Thiếu: {py_file}")

# 4. Kiểm tra database
print("\n[4] Kiểm tra database...")
if os.path.exists('shop.db'):
    size = os.path.getsize('shop.db')
    print(f"  ✓ shop.db ({size} bytes)")
    
    import sqlite3
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Kiểm tra bảng quan trọng
    required_tables = [
        'users', 'products', 'categories', 'orders', 
        'order_items', 'cart', 'payment_settings', 'order_payments'
    ]
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    existing_tables = [t[0] for t in cursor.fetchall()]
    
    for table in required_tables:
        if table in existing_tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"    ✓ {table}: {count} records")
        else:
            issues.append(f"Thiếu bảng: {table}")
            print(f"    ✗ Thiếu: {table}")
    
    # Cảnh báo bảng cũ
    if 'payment_methods' in existing_tables:
        issues.append("WARNING: Bảng payment_methods cũ vẫn còn tồn tại")
        print(f"    ⚠ WARNING: Bảng payment_methods cũ vẫn tồn tại")
    
    conn.close()
else:
    issues.append("Thiếu file shop.db")
    print("  ✗ Thiếu: shop.db")

# 5. Kiểm tra requirements.txt
print("\n[5] Kiểm tra dependencies...")
if os.path.exists('requirements.txt'):
    with open('requirements.txt', 'r', encoding='utf-8') as f:
        deps = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    print(f"  ✓ requirements.txt: {len(deps)} packages")
else:
    issues.append("Thiếu file requirements.txt")
    print("  ✗ Thiếu: requirements.txt")

# Tổng kết
print("\n" + "=" * 60)
print("KẾT QUẢ KIỂM TRA")
print("=" * 60)

if not issues:
    print("\n✅ WEBSITE HOÀN CHỈNH - Không có vấn đề nghiêm trọng!")
else:
    print(f"\n⚠️ Phát hiện {len(issues)} vấn đề:")
    for i, issue in enumerate(issues, 1):
        print(f"  {i}. {issue}")

print("\n" + "=" * 60)
