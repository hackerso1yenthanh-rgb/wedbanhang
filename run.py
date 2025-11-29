#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TechShop - Website Bán Hàng
Main runner script for the Flask application
"""

import os
import sys
from app import app, init_db

def main():
    """Main function to run the application"""
    
    print("🚀 Khởi động TechShop...")
    print("=" * 50)
    
    try:
        # Khởi tạo database
        print("📄 Đang khởi tạo database...")
        init_db()
        print("✅ Database đã sẵn sàng!")
        
        # Kiểm tra thư mục uploads
        upload_dir = os.path.join('static', 'images')
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)
            print("📁 Đã tạo thư mục upload images")
        
        print("\n🌟 TechShop đang chạy tại:")
        print("   🌐 Local:   http://localhost:5000")
        print("   🌐 Network: http://0.0.0.0:5000")
        print("\n👤 Tài khoản admin mặc định:")
        print("   📧 Username: admin")
        print("   🔑 Password: admin123")
        print("\n" + "=" * 50)
        print("📝 Nhấn Ctrl+C để dừng server")
        print("=" * 50)
        
        # Chạy Flask app
        app.run(
            debug=os.environ.get('FLASK_ENV') != 'production',
            host='0.0.0.0',
            port=5000,
            threaded=True
        )
        
    except KeyboardInterrupt:
        print("\n\n👋 Đang dừng server...")
        print("✅ Server đã dừng thành công!")
        
    except Exception as e:
        print(f"\n❌ Lỗi khởi động server: {str(e)}")
        print("💡 Hãy kiểm tra:")
        print("   1. Port 5000 có đang được sử dụng không")
        print("   2. Các dependencies đã được cài đặt chưa")
        print("   3. Quyền truy cập file/folder")
        sys.exit(1)

if __name__ == '__main__':
    main()