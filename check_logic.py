"""
Kiểm tra các vấn đề logic trong code
"""
import re

print("=" * 60)
print("KIỂM TRA LOGIC VÀ TÍNH NHẤT QUÁN")
print("=" * 60)

issues = []

# 1. Kiểm tra app.py
print("\n[1] Kiểm tra app.py...")
with open('app.py', 'r', encoding='utf-8') as f:
    app_content = f.read()

# Tìm các query đến payment_methods (bảng cũ)
if 'FROM payment_methods' in app_content or 'payment_methods WHERE' in app_content:
    issues.append("app.py: Vẫn còn query đến bảng payment_methods cũ")
    print("  ✗ Vẫn query bảng payment_methods cũ")
else:
    print("  ✓ Không còn query bảng payment_methods cũ")

# Kiểm tra xem có dùng payment_settings không
if 'FROM payment_settings' in app_content:
    print("  ✓ Đã dùng bảng payment_settings")
else:
    issues.append("app.py: Chưa dùng bảng payment_settings")
    print("  ✗ Chưa dùng bảng payment_settings")

# Kiểm tra allowed_file function
if 'def allowed_file' in app_content:
    print("  ✓ Có function allowed_file")
else:
    issues.append("app.py: Thiếu function allowed_file cho upload")
    print("  ✗ Thiếu function allowed_file")

# Kiểm tra UPLOAD_FOLDER
if 'UPLOAD_FOLDER' in app_content or "app.config['UPLOAD_FOLDER']" in app_content:
    print("  ✓ Có config UPLOAD_FOLDER")
else:
    issues.append("app.py: Thiếu config UPLOAD_FOLDER")
    print("  ✗ Thiếu config UPLOAD_FOLDER")

# 2. Kiểm tra admin_routes.py
print("\n[2] Kiểm tra admin_routes.py...")
with open('admin_routes.py', 'r', encoding='utf-8') as f:
    admin_content = f.read()

# Kiểm tra các route payment
payment_routes = [
    '/payment-settings',
    '/payment-methods/add',
    '/payment-methods/<int:payment_id>/edit',
    '/payment-methods/<int:payment_id>/toggle',
    '/payment-methods/<int:payment_id>/delete'
]

for route in payment_routes:
    pattern = f"@admin_bp.route\\('{re.escape(route)}'"
    if re.search(pattern, admin_content):
        print(f"  ✓ Có route {route}")
    else:
        issues.append(f"admin_routes.py: Thiếu route {route}")
        print(f"  ✗ Thiếu route {route}")

# Kiểm tra import secure_filename
if 'from werkzeug.utils import secure_filename' in admin_content:
    print("  ✓ Import secure_filename")
else:
    issues.append("admin_routes.py: Thiếu import secure_filename")
    print("  ✗ Thiếu import secure_filename")

# 3. Kiểm tra templates/checkout.html
print("\n[3] Kiểm tra checkout.html...")
with open('templates/checkout.html', 'r', encoding='utf-8') as f:
    checkout_content = f.read()

# Kiểm tra form
if 'method="POST"' in checkout_content and 'enctype="multipart/form-data"' in checkout_content:
    print("  ✓ Form có multipart/form-data cho upload")
else:
    issues.append("checkout.html: Form thiếu enctype multipart/form-data")
    print("  ✗ Form thiếu enctype")

# Kiểm tra payment_methods loop
if 'for method in payment_methods' in checkout_content:
    print("  ✓ Có loop payment_methods")
else:
    issues.append("checkout.html: Thiếu loop payment_methods")
    print("  ✗ Thiếu loop payment_methods")

# Kiểm tra QR code display
if 'method[6]' in checkout_content or 'qr_code' in checkout_content:
    print("  ✓ Có hiển thị QR code")
else:
    issues.append("checkout.html: Thiếu hiển thị QR code")
    print("  ✗ Thiếu hiển thị QR code")

# 4. Kiểm tra templates/admin/payment_settings.html
print("\n[4] Kiểm tra admin/payment_settings.html...")
try:
    with open('templates/admin/payment_settings.html', 'r', encoding='utf-8') as f:
        payment_admin_content = f.read()
    
    # Kiểm tra các modal
    if 'id="addPaymentModal"' in payment_admin_content:
        print("  ✓ Có modal thêm payment")
    else:
        issues.append("payment_settings.html: Thiếu modal thêm")
        print("  ✗ Thiếu modal thêm")
    
    if 'id="editPaymentModal"' in payment_admin_content:
        print("  ✓ Có modal edit payment")
    else:
        issues.append("payment_settings.html: Thiếu modal edit")
        print("  ✗ Thiếu modal edit")
    
    # Kiểm tra form upload QR
    if 'qr_code_file' in payment_admin_content:
        print("  ✓ Có input upload QR code")
    else:
        issues.append("payment_settings.html: Thiếu input upload QR")
        print("  ✗ Thiếu input upload QR")
    
except FileNotFoundError:
    issues.append("Thiếu file templates/admin/payment_settings.html")
    print("  ✗ File không tồn tại")

# 5. Kiểm tra menu admin
print("\n[5] Kiểm tra admin menu...")
with open('templates/admin/base.html', 'r', encoding='utf-8') as f:
    admin_base = f.read()

if "url_for('admin.payment_settings')" in admin_base:
    print("  ✓ Có menu link payment settings")
else:
    issues.append("admin/base.html: Thiếu menu link payment settings")
    print("  ✗ Thiếu menu link payment settings")

# 6. Kiểm tra cart.html
print("\n[6] Kiểm tra cart.html...")
try:
    with open('templates/cart.html', 'r', encoding='utf-8') as f:
        cart_content = f.read()
    
    if 'checkbox' in cart_content.lower() or 'checked' in cart_content:
        print("  ✓ Cart có checkbox chọn sản phẩm")
    else:
        issues.append("cart.html: Có thể thiếu checkbox chọn sản phẩm")
        print("  ⚠ Có thể thiếu checkbox chọn sản phẩm")
except FileNotFoundError:
    issues.append("Thiếu file templates/cart.html")
    print("  ✗ File không tồn tại")

# Tổng kết
print("\n" + "=" * 60)
print("KẾT QUẢ KIỂM TRA LOGIC")
print("=" * 60)

if not issues:
    print("\n✅ CODE LOGIC HOÀN CHỈNH!")
else:
    print(f"\n⚠️ Phát hiện {len(issues)} vấn đề:")
    for i, issue in enumerate(issues, 1):
        severity = "❌" if "Thiếu" in issue else "⚠️"
        print(f"  {severity} {i}. {issue}")

print("\n" + "=" * 60)
