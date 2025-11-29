"""
Script test và thêm dữ liệu mẫu cho hệ thống
"""

import sqlite3
from werkzeug.security import generate_password_hash

def add_sample_data():
    """Thêm dữ liệu mẫu vào database"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    print("🔄 Đang thêm dữ liệu mẫu...")
    
    # 1. Kiểm tra và thêm categories
    cursor.execute("SELECT COUNT(*) FROM categories")
    if cursor.fetchone()[0] < 5:
        print("📁 Thêm categories...")
        categories = [
            ('PC Gaming', 'Máy tính chơi game hiệu năng cao'),
            ('Laptop Gaming', 'Laptop chuyên game'),
            ('Màn hình', 'Màn hình máy tính các loại'),
            ('Bàn phím', 'Bàn phím cơ gaming'),
            ('Chuột', 'Chuột gaming chuyên nghiệp'),
            ('Tai nghe', 'Tai nghe gaming và văn phòng'),
            ('Linh kiện', 'Linh kiện máy tính')
        ]
        cursor.executemany("""
            INSERT OR IGNORE INTO categories (name, description) VALUES (?, ?)
        """, categories)
        print(f"   ✅ Đã thêm {len(categories)} categories")
    
    # 2. Kiểm tra và thêm products mẫu
    cursor.execute("SELECT COUNT(*) FROM products")
    product_count = cursor.fetchone()[0]
    
    if product_count < 20:
        print("📦 Thêm sản phẩm mẫu...")
        products = [
            # PC Gaming
            ('PC Gaming Core i5-13400F - RTX 4060', 'PC gaming hiệu năng cao với i5-13400F, RTX 4060, 16GB RAM, SSD 500GB', 25990000, 'pc_i5_rtx4060.jpg', 1, 15),
            ('PC Gaming Core i7-13700K - RTX 4070', 'PC gaming cao cấp với i7-13700K, RTX 4070, 32GB RAM, SSD 1TB', 39990000, 'pc_i7_rtx4070.jpg', 1, 10),
            ('PC Gaming Ryzen 5 7600X - RX 7700XT', 'PC gaming AMD với Ryzen 5 7600X, RX 7700XT, 16GB RAM', 28990000, 'pc_r5_rx7700.jpg', 1, 12),
            ('PC Gaming Core i9-13900K - RTX 4080', 'PC gaming siêu mạnh với i9-13900K, RTX 4080, 64GB RAM', 69990000, 'pc_i9_rtx4080.jpg', 1, 5),
            
            # Laptop Gaming
            ('Laptop MSI Gaming GF63 Thin i5-12450H', 'Laptop gaming MSI với i5-12450H, RTX 3050, 8GB RAM, 15.6" 144Hz', 18990000, 'laptop_msi_gf63.jpg', 2, 20),
            ('Laptop ASUS ROG Strix G16 i7-13650HX', 'ASUS ROG với i7-13650HX, RTX 4060, 16GB RAM, 16" 165Hz', 35990000, 'laptop_asus_rog.jpg', 2, 8),
            ('Laptop Acer Predator Helios 300', 'Acer Predator với i7-12700H, RTX 4070, 16GB RAM, 15.6" 240Hz', 42990000, 'laptop_acer_predator.jpg', 2, 6),
            ('Laptop Lenovo Legion 5 Pro', 'Lenovo Legion với Ryzen 7 7735HS, RTX 4060, 16GB RAM, 16" WQXGA', 32990000, 'laptop_lenovo_legion.jpg', 2, 10),
            
            # Màn hình
            ('Màn hình LG UltraGear 24" 144Hz', 'Màn hình gaming LG 24" Full HD IPS 144Hz 1ms', 4990000, 'monitor_lg_24.jpg', 3, 30),
            ('Màn hình ASUS TUF 27" 165Hz', 'Màn hình gaming ASUS 27" 2K IPS 165Hz HDR', 7990000, 'monitor_asus_27.jpg', 3, 25),
            ('Màn hình Samsung Odyssey G7 32"', 'Màn hình gaming cong 32" 4K 240Hz G-Sync', 15990000, 'monitor_samsung_32.jpg', 3, 10),
            ('Màn hình ViewSonic Elite 24" 240Hz', 'Màn hình gaming ViewSonic 24" Full HD 240Hz', 6490000, 'monitor_viewsonic.jpg', 3, 15),
            
            # Bàn phím
            ('Bàn phím cơ Logitech G Pro X', 'Bàn phím cơ gaming Logitech G Pro X TKL RGB', 3290000, 'keyboard_logitech_gpro.jpg', 4, 40),
            ('Bàn phím cơ Razer BlackWidow V3', 'Bàn phím cơ gaming Razer Full-size RGB Green Switch', 2990000, 'keyboard_razer_blackwidow.jpg', 4, 35),
            ('Bàn phím cơ SteelSeries Apex Pro', 'Bàn phím cơ gaming cao cấp với OmniPoint switch', 4990000, 'keyboard_steelseries_apex.jpg', 4, 20),
            
            # Chuột
            ('Chuột Logitech G502 Hero', 'Chuột gaming Logitech G502 Hero 25K DPI RGB', 1290000, 'mouse_logitech_g502.jpg', 5, 50),
            ('Chuột Razer DeathAdder V3', 'Chuột gaming Razer DeathAdder V3 30K DPI', 1790000, 'mouse_razer_deathadder.jpg', 5, 45),
            ('Chuột Corsair Dark Core RGB Pro', 'Chuột gaming không dây Corsair 18K DPI', 2290000, 'mouse_corsair_dark.jpg', 5, 30),
            
            # Tai nghe
            ('Tai nghe Logitech G733', 'Tai nghe gaming không dây Logitech G733 7.1 Surround', 2790000, 'headset_logitech_g733.jpg', 6, 25),
            ('Tai nghe HyperX Cloud II', 'Tai nghe gaming HyperX Cloud II 7.1 Virtual Surround', 1990000, 'headset_hyperx_cloud2.jpg', 6, 40),
            
            # Linh kiện
            ('CPU Intel Core i5-13400F', 'CPU Intel Core i5-13400F 10 nhân 16 luồng', 5490000, 'cpu_i5_13400f.jpg', 7, 30),
            ('VGA MSI RTX 4060 Ti 8GB', 'Card màn hình MSI GeForce RTX 4060 Ti Gaming X 8GB', 12990000, 'vga_rtx4060ti.jpg', 7, 15),
            ('RAM Kingston Fury 16GB DDR4', 'RAM Kingston Fury Beast RGB 16GB (2x8GB) DDR4 3200MHz', 1390000, 'ram_kingston_16gb.jpg', 7, 50),
            ('SSD Samsung 980 Pro 1TB', 'SSD Samsung 980 Pro NVMe M.2 1TB PCIe 4.0', 2890000, 'ssd_samsung_980pro.jpg', 7, 40),
        ]
        
        cursor.executemany("""
            INSERT INTO products (name, description, price, image, category_id, stock) 
            VALUES (?, ?, ?, ?, ?, ?)
        """, products)
        print(f"   ✅ Đã thêm {len(products)} sản phẩm")
    
    # 3. Kiểm tra admin user
    cursor.execute("SELECT COUNT(*) FROM users WHERE is_admin = 1")
    if cursor.fetchone()[0] == 0:
        print("👤 Tạo tài khoản admin...")
        admin_password = generate_password_hash('admin123')
        cursor.execute("""
            INSERT INTO users (username, email, password, is_admin) 
            VALUES (?, ?, ?, ?)
        """, ('admin', 'admin@techshop.vn', admin_password, 1))
        print("   ✅ Admin: admin / admin123")
    
    # 4. Tạo user demo
    cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'demo'")
    if cursor.fetchone()[0] == 0:
        print("👤 Tạo tài khoản demo...")
        demo_password = generate_password_hash('demo123')
        cursor.execute("""
            INSERT INTO users (username, email, password, is_admin) 
            VALUES (?, ?, ?, ?)
        """, ('demo', 'demo@techshop.vn', demo_password, 0))
        print("   ✅ Demo: demo / demo123")
    
    conn.commit()
    conn.close()
    
    print("\n✅ Hoàn tất! Dữ liệu mẫu đã được thêm vào database.")
    print("\n📊 Thống kê:")
    
    # Hiển thị thống kê
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM categories")
    print(f"   📁 Categories: {cursor.fetchone()[0]}")
    
    cursor.execute("SELECT COUNT(*) FROM products")
    print(f"   📦 Products: {cursor.fetchone()[0]}")
    
    cursor.execute("SELECT COUNT(*) FROM users")
    print(f"   👥 Users: {cursor.fetchone()[0]}")
    
    cursor.execute("SELECT COUNT(*) FROM banners")
    print(f"   🖼️  Banners: {cursor.fetchone()[0]}")
    
    conn.close()

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 TechShop - Thêm dữ liệu mẫu")
    print("=" * 60)
    add_sample_data()
    print("\n" + "=" * 60)
    print("🎉 Bạn có thể đăng nhập và test các chức năng:")
    print("   👤 Admin: admin / admin123")
    print("   👤 Demo:  demo / demo123")
    print("   🌐 URL:   http://localhost:5000")
    print("=" * 60)
