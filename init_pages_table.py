"""
Khởi tạo bảng pages để quản lý các trang nội dung
"""
import sqlite3

def init_pages_table():
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Tạo bảng pages
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slug TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            content TEXT,
            meta_description TEXT,
            is_active INTEGER DEFAULT 1,
            display_order INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Kiểm tra xem đã có dữ liệu chưa
    cursor.execute("SELECT COUNT(*) FROM pages")
    count = cursor.fetchone()[0]
    
    if count == 0:
        # Thêm các trang mặc định
        default_pages = [
            ('about', 'Giới Thiệu', '''
                <h2>Về Chúng Tôi</h2>
                <p>TechShop là cửa hàng chuyên cung cấp các sản phẩm công nghệ chất lượng cao với giá cả hợp lý.</p>
                <h3>Sứ Mệnh</h3>
                <p>Mang đến cho khách hàng những sản phẩm công nghệ tốt nhất với dịch vụ chăm sóc khách hàng tận tâm.</p>
                <h3>Tầm Nhìn</h3>
                <p>Trở thành cửa hàng công nghệ hàng đầu được khách hàng tin tưởng và lựa chọn.</p>
            ''', 'Thông tin về TechShop - cửa hàng công nghệ uy tín', 1, 1),
            
            ('warranty-policy', 'Chính Sách Bảo Hành', '''
                <h2>Chính Sách Bảo Hành</h2>
                <h3>1. Thời Gian Bảo Hành</h3>
                <ul>
                    <li>Laptop: 12-24 tháng tùy theo hãng</li>
                    <li>PC/Linh kiện: 12-36 tháng tùy theo sản phẩm</li>
                    <li>Phụ kiện: 6-12 tháng</li>
                </ul>
                <h3>2. Điều Kiện Bảo Hành</h3>
                <ul>
                    <li>Sản phẩm còn trong thời gian bảo hành</li>
                    <li>Có tem bảo hành, hóa đơn mua hàng</li>
                    <li>Lỗi do nhà sản xuất</li>
                </ul>
                <h3>3. Trường Hợp Không Bảo Hành</h3>
                <ul>
                    <li>Sản phẩm bị rơi vỡ, biến dạng</li>
                    <li>Sản phẩm bị cháy nổ do nguồn điện</li>
                    <li>Sản phẩm bị can thiệp bởi bên thứ 3</li>
                    <li>Tem bảo hành bị rách, mờ hoặc không còn</li>
                </ul>
            ''', 'Chính sách bảo hành sản phẩm tại TechShop', 1, 2),
            
            ('return-policy', 'Chính Sách Đổi Trả', '''
                <h2>Chính Sách Đổi Trả</h2>
                <h3>1. Thời Gian Đổi Trả</h3>
                <ul>
                    <li>Đổi trả trong vòng 7 ngày kể từ ngày mua hàng</li>
                    <li>Sản phẩm lỗi: Đổi mới trong 30 ngày đầu</li>
                </ul>
                <h3>2. Điều Kiện Đổi Trả</h3>
                <ul>
                    <li>Sản phẩm còn nguyên vẹn, không trầy xước</li>
                    <li>Đầy đủ hộp, phụ kiện, tài liệu kèm theo</li>
                    <li>Có hóa đơn mua hàng</li>
                    <li>Tem niêm phong còn nguyên vẹn</li>
                </ul>
                <h3>3. Quy Trình Đổi Trả</h3>
                <ol>
                    <li>Liên hệ hotline hoặc đến cửa hàng</li>
                    <li>Kiểm tra sản phẩm và điều kiện đổi trả</li>
                    <li>Xử lý đổi mới hoặc hoàn tiền trong 3-5 ngày</li>
                </ol>
            ''', 'Chính sách đổi trả sản phẩm tại TechShop', 1, 3),
            
            ('buying-guide', 'Hướng Dẫn Mua Hàng', '''
                <h2>Hướng Dẫn Mua Hàng</h2>
                <h3>Bước 1: Chọn Sản Phẩm</h3>
                <p>Tìm kiếm và chọn sản phẩm bạn muốn mua. Click vào sản phẩm để xem thông tin chi tiết.</p>
                
                <h3>Bước 2: Thêm Vào Giỏ Hàng</h3>
                <p>Click nút "Thêm vào giỏ hàng" và chọn số lượng mong muốn.</p>
                
                <h3>Bước 3: Xem Giỏ Hàng</h3>
                <p>Click vào biểu tượng giỏ hàng để xem các sản phẩm đã chọn. Bạn có thể điều chỉnh số lượng hoặc xóa sản phẩm.</p>
                
                <h3>Bước 4: Thanh Toán</h3>
                <p>Click "Thanh toán" và điền đầy đủ thông tin giao hàng:</p>
                <ul>
                    <li>Họ tên người nhận</li>
                    <li>Số điện thoại</li>
                    <li>Địa chỉ giao hàng</li>
                    <li>Ghi chú (nếu có)</li>
                </ul>
                
                <h3>Bước 5: Xác Nhận Đơn Hàng</h3>
                <p>Kiểm tra lại thông tin và click "Đặt hàng". Bạn sẽ nhận được thông báo xác nhận qua email/SMS.</p>
                
                <h3>Bước 6: Nhận Hàng</h3>
                <p>Đơn hàng sẽ được giao trong vòng 2-5 ngày. Vui lòng kiểm tra kỹ sản phẩm trước khi nhận.</p>
            ''', 'Hướng dẫn mua hàng online tại TechShop', 1, 4),
            
            ('news', 'Tin Tức', '''
                <h2>Tin Tức Công Nghệ</h2>
                <p>Cập nhật các tin tức mới nhất về công nghệ, sản phẩm mới và xu hướng công nghệ.</p>
                <h3>Tin Mới Nhất</h3>
                <p>Nội dung tin tức sẽ được cập nhật thường xuyên.</p>
            ''', 'Tin tức công nghệ mới nhất', 1, 5),
            
            ('promotions', 'Khuyến Mãi', '''
                <h2>Chương Trình Khuyến Mãi</h2>
                <h3>🎁 Khuyến Mãi Tháng Này</h3>
                <ul>
                    <li><strong>Giảm 10%</strong> cho đơn hàng từ 5 triệu</li>
                    <li><strong>Giảm 15%</strong> cho đơn hàng từ 10 triệu</li>
                    <li><strong>Giảm 20%</strong> cho đơn hàng từ 20 triệu</li>
                </ul>
                <h3>🎉 Ưu Đãi Đặc Biệt</h3>
                <ul>
                    <li>Miễn phí vận chuyển cho đơn hàng trên 1 triệu</li>
                    <li>Tặng quà cho khách hàng mua hàng lần đầu</li>
                    <li>Tích điểm thưởng cho mỗi đơn hàng</li>
                </ul>
                <p class="text-danger"><strong>Thời gian áp dụng:</strong> Đến hết tháng này</p>
            ''', 'Các chương trình khuyến mãi hấp dẫn tại TechShop', 1, 6)
        ]
        
        cursor.executemany('''
            INSERT INTO pages (slug, title, content, meta_description, is_active, display_order)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', default_pages)
        
        print(f"✓ Đã thêm {len(default_pages)} trang mặc định")
    
    conn.commit()
    conn.close()
    print("✓ Khởi tạo bảng pages thành công!")

if __name__ == '__main__':
    init_pages_table()
