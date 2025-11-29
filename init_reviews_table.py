# -*- coding: utf-8 -*-
"""
Script tạo bảng reviews trong database
"""

import sqlite3

def init_reviews_table():
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Tạo bảng reviews
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            user_id INTEGER,
            user_name VARCHAR(100) NOT NULL,
            rating INTEGER NOT NULL CHECK(rating >= 1 AND rating <= 5),
            comment TEXT,
            status VARCHAR(20) DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products (id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
        )
    ''')
    
    # Thêm một số đánh giá mẫu
    sample_reviews = [
        (31, None, 'Nguyễn Văn A', 5, 'Sản phẩm rất tốt, đúng như mô tả. Giao hàng nhanh!', 'approved'),
        (31, None, 'Trần Thị B', 4, 'Chất lượng ổn, giá hợp lý. Sẽ ủng hộ shop tiếp.', 'approved'),
        (30, None, 'Lê Văn C', 5, 'Máy chạy mượt, đóng gói cẩn thận. Rất hài lòng!', 'approved'),
        (29, None, 'Phạm Thị D', 3, 'Sản phẩm tạm được nhưng giao hơi chậm.', 'pending'),
    ]
    
    cursor.executemany('''
        INSERT INTO reviews (product_id, user_id, user_name, rating, comment, status)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', sample_reviews)
    
    conn.commit()
    
    # Kiểm tra kết quả
    cursor.execute("SELECT COUNT(*) FROM reviews")
    count = cursor.fetchone()[0]
    print(f"✅ Đã tạo bảng reviews với {count} đánh giá mẫu")
    
    conn.close()

if __name__ == '__main__':
    init_reviews_table()
