import sqlite3

conn = sqlite3.connect('shop.db')
cursor = conn.cursor()

# Lấy danh sách tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print("=== TABLES ===")
for table in tables:
    print(f"  - {table[0]}")

print("\n=== CHECKING KEY TABLES ===")

# Kiểm tra orders table
try:
    cursor.execute('PRAGMA table_info(orders)')
    orders_cols = cursor.fetchall()
    print("\n[ORDERS] Columns:")
    for col in orders_cols:
        print(f"  {col[1]} ({col[2]})")
except Exception as e:
    print(f"[ERROR] Orders table: {e}")

# Kiểm tra payment_settings
try:
    cursor.execute('PRAGMA table_info(payment_settings)')
    payment_cols = cursor.fetchall()
    print("\n[PAYMENT_SETTINGS] Columns:")
    for col in payment_cols:
        print(f"  {col[1]} ({col[2]})")
    
    cursor.execute('SELECT * FROM payment_settings')
    methods = cursor.fetchall()
    print(f"\n[PAYMENT_SETTINGS] Records: {len(methods)}")
    for m in methods:
        print(f"  ID:{m[0]} - {m[1]} (Enabled: {m[2]})")
except Exception as e:
    print(f"[ERROR] Payment_settings: {e}")

# Kiểm tra payment_methods (bảng cũ)
try:
    cursor.execute('PRAGMA table_info(payment_methods)')
    old_cols = cursor.fetchall()
    if old_cols:
        print("\n[WARNING] Old payment_methods table exists!")
except sqlite3.Error:
    print("\n[OK] No old payment_methods table")

# Kiểm tra order_payments
try:
    cursor.execute('PRAGMA table_info(order_payments)')
    op_cols = cursor.fetchall()
    if op_cols:
        print("\n[ORDER_PAYMENTS] Columns:")
        for col in op_cols:
            print(f"  {col[1]} ({col[2]})")
    else:
        print("\n[ERROR] order_payments table missing!")
except Exception as e:
    print(f"\n[ERROR] order_payments: {e}")

# Kiểm tra cart
try:
    cursor.execute('SELECT COUNT(*) FROM cart')
    cart_count = cursor.fetchone()[0]
    print(f"\n[CART] Total items: {cart_count}")
except Exception as e:
    print(f"[ERROR] Cart: {e}")

# Kiểm tra products
try:
    cursor.execute('SELECT COUNT(*) FROM products')
    prod_count = cursor.fetchone()[0]
    print(f"[PRODUCTS] Total: {prod_count}")
except Exception as e:
    print(f"[ERROR] Products: {e}")

# Kiểm tra categories
try:
    cursor.execute('SELECT COUNT(*) FROM categories')
    cat_count = cursor.fetchone()[0]
    print(f"[CATEGORIES] Total: {cat_count}")
except Exception as e:
    print(f"[ERROR] Categories: {e}")

conn.close()
print("\n=== CHECK COMPLETE ===")
