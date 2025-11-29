from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, g
import threading
import os
from dotenv import load_dotenv
from authlib.integrations.flask_client import OAuth

# Load environment variables from .env file
load_dotenv()

# Import admin blueprint
from models.chat import init_chat_table
init_chat_table()

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Vui lòng đăng nhập!', 'warning')
            return redirect(url_for('login'))
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        cursor.execute("SELECT is_admin FROM users WHERE id = ?", (session['user_id'],))
        user = cursor.fetchone()
        conn.close()
        if not user or not user[0]:
            flash('Bạn không có quyền truy cập!', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# ============ CHAT SUPPORT API ============
def register_chat_routes(app):
    @app.route('/api/chat/send', methods=['POST'])
    @limiter.limit("30 per minute")
    def chat_send():
        user_id = session.get('user_id')
        username = session.get('username', None)
        data = request.get_json()
        msg = sanitize_input(data.get('message', '').strip())
        if not msg or len(msg) > 1000:
            return jsonify({'success': False, 'error': 'Invalid message'}), 400
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO chat_messages (user_id, username, message, is_admin, created_at, is_read)
            VALUES (?, ?, ?, 0, CURRENT_TIMESTAMP, 0)
        ''', (user_id, username, msg))
        conn.commit()
        conn.close()
        return jsonify({'success': True})

    @app.route('/api/chat/messages')
    def chat_messages():
        user_id = session.get('user_id')
        is_admin = session.get('is_admin', 0)
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        if is_admin:
            cursor.execute('SELECT * FROM chat_messages ORDER BY created_at ASC LIMIT 100')
        else:
            cursor.execute('SELECT * FROM chat_messages WHERE user_id IS NULL OR user_id=? ORDER BY created_at ASC LIMIT 100', (user_id,))
        rows = cursor.fetchall()
        conn.close()
        # Trả về dạng list dict
        result = []
        for row in rows:
            result.append({
                'id': row[0],
                'user_id': row[1],
                'username': row[2],
                'message': row[3],
                'is_admin': row[4],
                'created_at': row[5],
                'is_read': row[6],
            })
        return jsonify(result)

    # Admin gửi trả lời
    @app.route('/api/chat/admin_send', methods=['POST'])
    @admin_required
    def chat_admin_send():
        data = request.get_json()
        msg = data.get('message', '').strip()
        user_id = data.get('user_id')
        if not msg or not user_id:
            return jsonify({'success': False, 'error': 'Thiếu thông tin'}), 400
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO chat_messages (user_id, username, message, is_admin, created_at, is_read)
            VALUES (?, ?, ?, 1, CURRENT_TIMESTAMP, 0)
        ''', (user_id, 'Admin', msg))
        conn.commit()
        conn.close()
        return jsonify({'success': True})


# ========== FLASK APP INIT & CONFIG ==========
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from datetime import datetime
import sqlite3
from functools import wraps
import json
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_wtf.csrf import CSRFProtect
try:
    from flask_talisman import Talisman
except ImportError:
    Talisman = None  # Talisman không bắt buộc cho development
import re
import html
import secrets

# Import admin blueprint
from admin_routes import admin_bp

def allowed_file(filename):
    """Kiểm tra file có được phép upload không"""
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def sanitize_input(text):
    """Làm sạch input để tránh XSS"""
    if not text:
        return text
    return html.escape(str(text).strip())

def validate_phone(phone):
    """Validate số điện thoại Việt Nam"""
    pattern = r'^(0[3|5|7|8|9])+([0-9]{8})$'
    return re.match(pattern, phone.replace('-', '').replace(' ', '')) is not None

def validate_email(email):
    """Validate email"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """Validate password strength"""
    if len(password) < 8:
        return False, "Mật khẩu phải có ít nhất 8 ký tự"
    if not re.search(r'[A-Z]', password):
        return False, "Mật khẩu phải có ít nhất 1 chữ hoa"
    if not re.search(r'[a-z]', password):
        return False, "Mật khẩu phải có ít nhất 1 chữ thường"
    if not re.search(r'[0-9]', password):
        return False, "Mật khẩu phải có ít nhất 1 số"
    return True, "OK"

app = Flask(__name__)
# Secure secret key from environment or generate random
app.secret_key = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
app.config['UPLOAD_FOLDER'] = 'static/images'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['WTF_CSRF_ENABLED'] = True
app.config['WTF_CSRF_TIME_LIMIT'] = None  # No time limit for CSRF tokens
app.config['SESSION_COOKIE_SECURE'] = os.environ.get('FLASK_ENV') == 'production'
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Strict'

# OAuth Configuration
app.config['GOOGLE_CLIENT_ID'] = os.environ.get('GOOGLE_CLIENT_ID')
app.config['GOOGLE_CLIENT_SECRET'] = os.environ.get('GOOGLE_CLIENT_SECRET')
app.config['FACEBOOK_CLIENT_ID'] = os.environ.get('FACEBOOK_CLIENT_ID')
app.config['FACEBOOK_CLIENT_SECRET'] = os.environ.get('FACEBOOK_CLIENT_SECRET')

# Initialize OAuth
oauth = OAuth(app)

# Register Google OAuth
google = oauth.register(
    name='google',
    client_id=app.config['GOOGLE_CLIENT_ID'],
    client_secret=app.config['GOOGLE_CLIENT_SECRET'],
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile'
    }
)

# Register Facebook OAuth
facebook = oauth.register(
    name='facebook',
    client_id=app.config['FACEBOOK_CLIENT_ID'],
    client_secret=app.config['FACEBOOK_CLIENT_SECRET'],
    access_token_url='https://graph.facebook.com/oauth/access_token',
    authorize_url='https://www.facebook.com/dialog/oauth',
    api_base_url='https://graph.facebook.com/',
    client_kwargs={
        'scope': 'email public_profile'
    }
)

# Initialize Security Extensions
csrf = CSRFProtect(app)
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"
)

# Security headers (only in production)
if os.environ.get('FLASK_ENV') == 'production' and Talisman:
    Talisman(app, 
             force_https=True,
             strict_transport_security=True,
             content_security_policy={
                 'default-src': "'self'",
                 'script-src': ["'self'", "'unsafe-inline'", "https://cdn.jsdelivr.net", "https://www.googletagmanager.com"],
                 'style-src': ["'self'", "'unsafe-inline'", "https://cdn.jsdelivr.net", "https://fonts.googleapis.com"],
                 'img-src': ["'self'", "data:", "https:"],
                 'font-src': ["'self'", "https://fonts.gstatic.com", "https://cdn.jsdelivr.net"]
             })

# Đăng ký Blueprint
app.register_blueprint(admin_bp)

# Context processor để inject header data vào tất cả template
@app.context_processor
def inject_header_data():
    """Tự động thêm header data vào mọi template"""
    header_data = get_header_data()
    
    # Thêm cart count nếu user đã login
    cart_count = 0
    if 'user_id' in session:
        try:
            conn = sqlite3.connect('shop.db')
            cursor = conn.cursor()
            cursor.execute("SELECT COALESCE(SUM(quantity), 0) FROM cart WHERE user_id = ?", (session['user_id'],))
            cart_count = cursor.fetchone()[0]
            conn.close()
        except sqlite3.Error:
            cart_count = 0
    
    header_data['cart_count'] = cart_count
    return header_data

@app.context_processor
def inject_social_chat():
    """Tự động thêm social chat vào mọi template"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT platform, link, icon, color
        FROM social_chat 
        WHERE enabled = 1 
        ORDER BY position
    ''')
    
    social_chats = cursor.fetchall()
    conn.close()
    
    return {'social_chats': social_chats}

@app.context_processor
def inject_footer_data():
    """Tự động thêm footer data vào mọi template"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Lấy dữ liệu footer theo section
    cursor.execute('''
        SELECT section, title, content, link, icon, display_order 
        FROM footer_settings 
        WHERE is_enabled = 1 
        ORDER BY section, display_order
    ''')
    
    footer_items = cursor.fetchall()
    conn.close()
    
    # Nhóm theo section
    footer_data = {
        'company': [],
        'support': [],
        'about': [],
        'social': [],
        'payment': [],
        'business': []
    }
    
    for item in footer_items:
        section = item[0]
        if section in footer_data:
            footer_data[section].append({
                'title': item[1],
                'content': item[2],
                'link': item[3],
                'icon': item[4],
                'order': item[5]
            })
    
    return {'footer_data': footer_data}

# Database initialization
def init_db():
    """Khởi tạo database với các bảng cần thiết"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Bảng users
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            is_admin INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Bảng categories
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT
        )
    ''')
    
    # Bảng products
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            image TEXT,
            category_id INTEGER,
            stock INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories (id)
        )
    ''')
    
    # Bảng orders
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            total REAL NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Bảng order_items
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    # Bảng cart (giỏ hàng tạm thời)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cart (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    # Bảng banners
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS banners (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subtitle TEXT,
            image TEXT NOT NULL,
            link_url TEXT,
            button_text TEXT,
            banner_type TEXT DEFAULT 'main',
            position TEXT DEFAULT 'main',
            is_active INTEGER DEFAULT 1,
            display_order INTEGER DEFAULT 0,
            background_color TEXT DEFAULT '#007bff',
            text_color TEXT DEFAULT '#ffffff',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Bảng admin_settings
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            setting_key TEXT UNIQUE NOT NULL,
            setting_value TEXT,
            description TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Thêm dữ liệu mẫu nếu chưa có
    cursor.execute("SELECT COUNT(*) FROM categories")
    if cursor.fetchone()[0] == 0:
        categories = [
            ('Điện thoại', 'Điện thoại thông minh các loại'),
            ('Laptop', 'Máy tính xách tay'),
            ('Phụ kiện', 'Phụ kiện điện tử'),
            ('Tablet', 'Máy tính bảng')
        ]
        cursor.executemany("INSERT INTO categories (name, description) VALUES (?, ?)", categories)
    
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        products = [
            ('iPhone 15 Pro', 'Điện thoại iPhone 15 Pro mới nhất', 29990000, 'iphone15pro.jpg', 1, 50),
            ('Samsung Galaxy S24', 'Điện thoại Samsung Galaxy S24', 24990000, 'samsungs24.jpg', 1, 30),
            ('MacBook Air M3', 'Laptop MacBook Air với chip M3', 32990000, 'macbookair.jpg', 2, 20),
            ('Dell XPS 13', 'Laptop Dell XPS 13 cao cấp', 25990000, 'dellxps13.jpg', 2, 15),
            ('AirPods Pro 3', 'Tai nghe không dây AirPods Pro', 6990000, 'airpods.jpg', 3, 100),
            ('iPad Pro 12.9', 'Máy tính bảng iPad Pro 12.9 inch', 26990000, 'ipadpro.jpg', 4, 25)
        ]
        cursor.executemany("INSERT INTO products (name, description, price, image, category_id, stock) VALUES (?, ?, ?, ?, ?, ?)", products)
    
    # Thêm dữ liệu mẫu cho banners
    cursor.execute("SELECT COUNT(*) FROM banners")
    if cursor.fetchone()[0] == 0:
        banners = [
            # Main banners (banner lớn có carousel)
            ('RTX 50 SERIES', 'Thế hệ đồ họa mới với hiệu năng vượt trội', 'banner-main1.jpg', '/products?category=1', 'Khám phá ngay', 'main', 'main-1', 1, 1, 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', '#ffffff'),
            ('Gaming Laptop Sale', 'Ưu đãi lên đến 30% laptop gaming', 'banner-main2.jpg', '/products?category=2', 'Mua ngay', 'main', 'main-2', 1, 2, 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)', '#ffffff'),
            ('PC Gaming Setup', 'Combo PC Gaming hoàn chỉnh giá tốt nhất', 'banner-main3.jpg', '/products', 'Xem ngay', 'main', 'main-3', 1, 3, 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)', '#ffffff'),
            
            # Small banners (bên phải)
            ('Tặng màn hình GAMING 240Hz', 'Khi mua PC Gaming', 'banner-small1.jpg', '/products', 'Chi tiết', 'small', 'right-1', 1, 1, '#007bff', '#ffffff'),
            ('Giảm 26%', 'Bàn phím cơ Gaming', 'banner-small2.jpg', '/products?category=3', 'Mua ngay', 'small', 'right-2', 1, 2, '#9b59b6', '#ffffff'),
            ('PC Giảm 500K', 'HSSV được ưu đãi đặc biệt', 'banner-small3.jpg', '/products', 'Ưu đãi', 'small', 'right-3', 1, 3, '#e74c3c', '#ffffff'),
            
            # Bottom banners (dưới cùng)
            ('Chuột Gaming Sale 70%', 'Deal hot chuột gaming', 'banner-bottom1.jpg', '/products', 'Mua ngay', 'small', 'bottom-1', 1, 1, '#f39c12', '#ffffff'),
            ('Màn hình Gaming -51%', 'Màn hình chuyên game giá shock', 'banner-bottom2.jpg', '/products', 'Xem ngay', 'small', 'bottom-2', 1, 2, '#1abc9c', '#ffffff'),
            ('Gaming Gear 30K', 'Phụ kiện gaming giá rẻ', 'banner-bottom3.jpg', '/products', 'Mua ngay', 'small', 'bottom-3', 1, 3, '#3498db', '#ffffff'),
            ('PC từ 9.990.000đ', 'PC cao cấp giá tốt nhất', 'banner-bottom4.jpg', '/products', 'Chi tiết', 'small', 'bottom-4', 1, 4, '#2c3e50', '#ffffff')
        ]
        cursor.executemany("INSERT INTO banners (title, subtitle, image, link_url, button_text, banner_type, position, is_active, display_order, background_color, text_color) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", banners)
    
    # Thêm admin settings mặc định
    cursor.execute("SELECT COUNT(*) FROM admin_settings")
    if cursor.fetchone()[0] == 0:
        settings = [
            ('site_name', 'TechShop', 'Tên website'),
            ('site_description', 'Cửa hàng công nghệ hàng đầu Việt Nam', 'Mô tả website'),
            ('contact_email', 'contact@techshop.vn', 'Email liên hệ'),
            ('contact_phone', '0123-456-789', 'Số điện thoại liên hệ'),
            ('facebook_url', 'https://facebook.com/techshop', 'Link Facebook'),
            ('instagram_url', 'https://instagram.com/techshop', 'Link Instagram'),
            ('banner_auto_slide', '5000', 'Thời gian tự động chuyển banner (ms)'),
            ('products_per_page', '12', 'Số sản phẩm hiển thị mỗi trang')
        ]
        cursor.executemany("INSERT INTO admin_settings (setting_key, setting_value, description) VALUES (?, ?, ?)", settings)
    
    # Tạo admin user mặc định
    cursor.execute("SELECT COUNT(*) FROM users WHERE is_admin = 1")
    if cursor.fetchone()[0] == 0:
        admin_password = generate_password_hash('admin123')
        cursor.execute("INSERT INTO users (username, email, password, is_admin) VALUES (?, ?, ?, ?)",
                      ('admin', 'admin@shop.com', admin_password, 1))
    
    conn.commit()
    conn.close()

# Decorator để kiểm tra đăng nhập
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Vui lòng đăng nhập để tiếp tục!', 'warning')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

# Decorator để kiểm tra admin
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Vui lòng đăng nhập!', 'warning')
            return redirect(url_for('login'))
        
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        cursor.execute("SELECT is_admin FROM users WHERE id = ?", (session['user_id'],))
        user = cursor.fetchone()
        conn.close()
        
        if not user or not user[0]:
            flash('Bạn không có quyền truy cập!', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def get_header_data():
    """Lấy dữ liệu header cho tất cả trang"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Lấy header settings
    try:
        cursor.execute("SELECT * FROM header_settings LIMIT 1")
        header_settings = cursor.fetchone()
    except:
        header_settings = None
    
    # Lấy menu items
    try:
        cursor.execute("SELECT * FROM menu_items WHERE is_active = 1 AND menu_type = 'top' ORDER BY display_order")
        top_menu = cursor.fetchall()
        
        cursor.execute("SELECT * FROM menu_items WHERE is_active = 1 AND menu_type = 'main' ORDER BY display_order")
        main_menu = cursor.fetchall()
    except:
        top_menu = []
        main_menu = []
    
    # Lấy showrooms
    try:
        cursor.execute("SELECT * FROM showrooms ORDER BY display_order")
        showrooms_list = cursor.fetchall()
    except:
        showrooms_list = []
    
    # Lấy top banner
    try:
        cursor.execute("SELECT * FROM top_banner WHERE is_active = 1 LIMIT 1")
        top_banner = cursor.fetchone()
    except:
        top_banner = None
    
    # Lấy categories cho mega menu với icon mapping và filters
    try:
        cursor.execute("SELECT id, name, description FROM categories ORDER BY name")
        categories = cursor.fetchall()
        
        # Icon mapping cho từng category
        icon_map = {
            'Điện thoại': 'fa-mobile-alt',
            'Laptop': 'fa-laptop',
            'Laptop Gaming': 'fa-laptop-code',
            'Tablet': 'fa-tablet-alt',
            'PC Gaming': 'fa-desktop',
            'Màn hình': 'fa-tv',
            'Bàn phím': 'fa-keyboard',
            'Chuột': 'fa-mouse',
            'Tai nghe': 'fa-headphones-alt',
            'Linh kiện': 'fa-microchip',
            'Phụ kiện': 'fa-plug'
        }
        
        # Thêm icon và lấy filters cho mỗi category
        mega_menu_categories = []
        for cat in categories:
            cat_id, cat_name, cat_desc = cat
            icon = icon_map.get(cat_name, 'fa-tag')
            
            # Lấy filters cho category này
            cursor.execute("""
                SELECT filter_type, filter_name, filter_value, display_order 
                FROM category_filters 
                WHERE category_id = ? AND is_active = 1 
                ORDER BY filter_type, display_order
            """, (cat_id,))
            filters = cursor.fetchall()
            
            # Nhóm filters theo type
            filters_grouped = {}
            for f_type, f_name, f_value, f_order in filters:
                if f_name not in filters_grouped:
                    filters_grouped[f_name] = []
                filters_grouped[f_name].append((f_type, f_value))
            
            # Chỉ thêm filters_grouped nếu có data, nếu không thì None
            filters_data = filters_grouped if filters_grouped else None
            print(f"Category {cat_name} (ID: {cat_id}): has {len(filters_grouped)} filter groups, filters_data: {filters_data is not None}")
            mega_menu_categories.append((cat_id, cat_name, cat_desc, icon, filters_data))
    except Exception as e:
        print(f"Error loading mega menu: {e}")
        mega_menu_categories = []
    
    conn.close()
    
    return {
        'header_settings': header_settings,
        'top_menu': top_menu,
        'main_menu': main_menu,
        'showrooms_list': showrooms_list,
        'top_banner': top_banner,
        'mega_menu_categories': mega_menu_categories
    }

@app.route('/')
def index():
    """Trang chủ hiển thị sản phẩm"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Lấy banners theo loại mới
    try:
        # Main carousel banners
        cursor.execute("SELECT * FROM banners WHERE is_active = 1 AND banner_type = 'main' AND position = 'carousel' ORDER BY display_order")
        main_banners = cursor.fetchall()
        
        # Right side banners
        cursor.execute("SELECT * FROM banners WHERE is_active = 1 AND position = 'right' ORDER BY display_order")
        right_banners = cursor.fetchall()
        
        # Middle row promotion banners
        cursor.execute("SELECT * FROM banners WHERE is_active = 1 AND position IN ('middle-left', 'middle-center', 'middle-right') ORDER BY display_order")
        promotion_banners = cursor.fetchall()
        
        # Bottom row deal banners
        cursor.execute("SELECT * FROM banners WHERE is_active = 1 AND position = 'bottom' ORDER BY display_order")
        deal_banners = cursor.fetchall()
        
        # Vertical side banners
        cursor.execute("SELECT * FROM banners WHERE is_active = 1 AND position = 'left-vertical' ORDER BY display_order LIMIT 1")
        left_vertical_banner = cursor.fetchone()
        
        cursor.execute("SELECT * FROM banners WHERE is_active = 1 AND position = 'right-vertical' ORDER BY display_order LIMIT 1")
        right_vertical_banner = cursor.fetchone()
        
        # After viewed promotional banners
        cursor.execute("SELECT * FROM banners WHERE is_active = 1 AND position = 'after-viewed-left' ORDER BY display_order LIMIT 1")
        after_viewed_left = cursor.fetchone()
        
        cursor.execute("SELECT * FROM banners WHERE is_active = 1 AND position = 'after-viewed-right' ORDER BY display_order LIMIT 1")
        after_viewed_right = cursor.fetchone()
        
        # Nếu không có banner theo loại mới, lấy fallback
        if not main_banners:
            cursor.execute("SELECT * FROM banners WHERE is_active = 1 ORDER BY display_order LIMIT 3")
            main_banners = cursor.fetchall()
            
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        # Fallback cho database cũ
        cursor.execute("SELECT * FROM banners WHERE is_active = 1 ORDER BY display_order LIMIT 3")
        main_banners = cursor.fetchall()
        right_banners = []
        promotion_banners = []
        deal_banners = []
        left_vertical_banner = None
        right_vertical_banner = None
    except sqlite3.OperationalError:
        # Fallback cho database cũ không có cột banner_type
        cursor.execute("SELECT * FROM banners WHERE is_active = 1 ORDER BY display_order")
        all_banners = cursor.fetchall()
        main_banners = all_banners[:3] if all_banners else []
        right_banners = []
        promotion_banners = []
        deal_banners = []
        left_vertical_banner = None
        right_vertical_banner = None
        after_viewed_left = None
        after_viewed_right = None
    
    # Lấy tất cả categories trước
    cursor.execute("SELECT * FROM categories")
    categories = cursor.fetchall()
    
    # Tìm category_id của từng loại sản phẩm
    pc_category_ids = []
    laptop_category_ids = []
    monitor_category_ids = []
    
    for cat in categories:
        cat_name = cat[1].lower()
        if 'pc' in cat_name or 'máy tính bộ' in cat_name or 'máy bộ' in cat_name:
            pc_category_ids.append(cat[0])
        if 'laptop' in cat_name:
            laptop_category_ids.append(cat[0])
        if 'màn hình' in cat_name or 'monitor' in cat_name:
            monitor_category_ids.append(cat[0])
    
    # Lấy các sản phẩm mới nhất (cho section Đã xem)
    cursor.execute('''
        SELECT p.*, c.name as category_name 
        FROM products p 
        LEFT JOIN categories c ON p.category_id = c.id 
        ORDER BY p.created_at DESC 
        LIMIT 8
    ''')
    products = cursor.fetchall()
    
    # PC bán chạy
    if pc_category_ids:
        placeholders = ','.join('?' * len(pc_category_ids))
        cursor.execute(f'''
            SELECT p.*, c.name as category_name 
            FROM products p 
            LEFT JOIN categories c ON p.category_id = c.id 
            WHERE p.category_id IN ({placeholders})
            ORDER BY p.created_at DESC 
            LIMIT 12
        ''', pc_category_ids)
        pc_products = cursor.fetchall()
    else:
        pc_products = []
    
    # Laptop gaming bán chạy
    if laptop_category_ids:
        placeholders = ','.join('?' * len(laptop_category_ids))
        cursor.execute(f'''
            SELECT p.*, c.name as category_name 
            FROM products p 
            LEFT JOIN categories c ON p.category_id = c.id 
            WHERE p.category_id IN ({placeholders})
            ORDER BY p.created_at DESC 
            LIMIT 12
        ''', laptop_category_ids)
        laptop_products = cursor.fetchall()
    else:
        laptop_products = []
    
    # Màn hình chính hãng
    if monitor_category_ids:
        placeholders = ','.join('?' * len(monitor_category_ids))
        cursor.execute(f'''
            SELECT p.*, c.name as category_name 
            FROM products p 
            LEFT JOIN categories c ON p.category_id = c.id 
            WHERE p.category_id IN ({placeholders})
            ORDER BY p.created_at DESC 
            LIMIT 12
        ''', monitor_category_ids)
        monitor_products = cursor.fetchall()
    else:
        monitor_products = []
    
    # Lấy inline banners (banner quảng cáo giữa sections)
    try:
        cursor.execute('''
            SELECT * FROM inline_banners 
            WHERE is_active = 1 
            ORDER BY position ASC
        ''')
        inline_banners = cursor.fetchall()
    except:
        inline_banners = []
    
    # Lấy section settings để hiển thị động
    try:
        cursor.execute('''
            SELECT id, section_key, section_title, section_color, filter_tags, display_order, is_active 
            FROM section_settings 
            WHERE is_active = 1 
            ORDER BY display_order ASC
        ''')
        section_settings = cursor.fetchall()
        
        # Chuyển đổi sang dict để dễ sử dụng trong template
        sections_data = {}
        for section in section_settings:
            section_dict = {
                'id': section[0],
                'key': section[1],
                'title': section[2],
                'color': section[3],
                'filter_tags': section[4].split(',') if section[4] else [],
                'display_order': section[5],
                'is_active': section[6],
                'products': []  # Mặc định rỗng, sẽ load sản phẩm mới nhất
            }
            
            # Load sản phẩm cho section mới (không phải 3 section cố định)
            if section[1] not in ['pc_section', 'laptop_section', 'monitor_section']:
                # Ưu tiên: Nếu có category_ids được chọn thì dùng
                category_ids_str = section[7] if len(section) > 7 else None
                
                if category_ids_str and category_ids_str.strip():
                    # Lấy sản phẩm theo category_ids đã chọn
                    cat_ids = [int(cid.strip()) for cid in category_ids_str.split(',') if cid.strip()]
                    if cat_ids:
                        placeholders = ','.join('?' * len(cat_ids))
                        cursor.execute(f'''
                            SELECT p.*, c.name as category_name 
                            FROM products p 
                            LEFT JOIN categories c ON p.category_id = c.id 
                            WHERE p.category_id IN ({placeholders})
                            ORDER BY p.created_at DESC 
                            LIMIT 6
                        ''', cat_ids)
                        section_dict['products'] = cursor.fetchall()
                    else:
                        section_dict['products'] = []
                else:
                    # Fallback: Tự động phát hiện từ section_key và section_title
                    search_keywords = []
                    section_key_lower = section[1].lower()
                    section_title_lower = section[2].lower()
                    
                    keyword_mapping = {
                        'bàn phím': ['bàn phím', 'keyboard'],
                        'phím': ['bàn phím', 'keyboard'],
                        'keyboard': ['bàn phím', 'keyboard'],
                        'chuột': ['chuột', 'mouse'],
                        'mouse': ['chuột', 'mouse'],
                        'tai nghe': ['tai nghe', 'headset'],
                        'headset': ['tai nghe', 'headset'],
                        'ghế': ['ghế', 'chair'],
                        'chair': ['ghế', 'chair'],
                        'bàn': ['bàn làm việc'],
                        'desk': ['bàn làm việc'],
                        'case': ['case', 'vỏ case'],
                        'vỏ': ['case', 'vỏ case'],
                        'cooling': ['tản nhiệt', 'fan'],
                        'tản nhiệt': ['tản nhiệt', 'fan'],
                        'nguồn': ['nguồn'],
                        'psu': ['nguồn'],
                        'ram': ['ram'],
                        'ssd': ['ssd', 'ổ ssd'],
                        'ổ cứng': ['ssd', 'ổ cứng', 'hdd'],
                        'vga': ['vga', 'card màn hình'],
                        'card': ['vga', 'card màn hình'],
                        'cpu': ['cpu', 'bộ xử lý'],
                        'bộ xử lý': ['cpu', 'bộ xử lý']
                    }
                    
                    # Tìm trong cả key và title
                    for key, keywords in keyword_mapping.items():
                        if key in section_key_lower or key in section_title_lower:
                            search_keywords = keywords
                            break
                    
                    if search_keywords:
                        category_conditions = ' OR '.join(['LOWER(c.name) LIKE ?' for _ in search_keywords])
                        category_params = [f'%{kw}%' for kw in search_keywords]
                        
                        cursor.execute(f'''
                            SELECT DISTINCT c.id 
                            FROM categories c 
                            WHERE {category_conditions}
                        ''', category_params)
                        matching_categories = [row[0] for row in cursor.fetchall()]
                        
                        if matching_categories:
                            placeholders = ','.join('?' * len(matching_categories))
                            cursor.execute(f'''
                                SELECT p.*, c.name as category_name 
                                FROM products p 
                                LEFT JOIN categories c ON p.category_id = c.id 
                                WHERE p.category_id IN ({placeholders})
                                ORDER BY p.created_at DESC 
                                LIMIT 6
                            ''', matching_categories)
                            section_dict['products'] = cursor.fetchall()
                        else:
                            section_dict['products'] = []
                    else:
                        # Lấy sản phẩm mới nhất nếu không tìm thấy keyword
                        cursor.execute('''
                            SELECT p.*, c.name as category_name 
                            FROM products p 
                            LEFT JOIN categories c ON p.category_id = c.id 
                            ORDER BY p.created_at DESC 
                            LIMIT 6
                        ''')
                        section_dict['products'] = cursor.fetchall()
            
            sections_data[section[1]] = section_dict
    except Exception as e:
        print(f"Error loading sections: {e}")
        # Fallback nếu chưa có bảng section_settings
        sections_data = {
            'pc_section': {
                'title': 'PC bán chạy',
                'color': '#0984e3',
                'filter_tags': ['Tất cả', 'MSI', 'ASUS', 'ACER', 'Lenovo', 'HP'],
                'is_active': True,
                'products': []
            },
            'laptop_section': {
                'title': 'Laptop gaming bán chạy',
                'color': '#00b894',
                'filter_tags': ['Tất cả', 'MSI', 'ASUS', 'ACER', 'Lenovo', 'HP'],
                'is_active': True,
                'products': []
            },
            'monitor_section': {
                'title': 'Màn hình chính hãng',
                'color': '#e17055',
                'filter_tags': ['Tất cả', 'MSI', 'ASUS', 'ACER', 'Lenovo', 'HP'],
                'is_active': True,
                'products': []
            }
        }
    
    # Lấy homepage categories
    try:
        cursor.execute('''
            SELECT id, name, icon, image_url, link_url, display_order 
            FROM homepage_categories 
            WHERE is_active = 1 
            ORDER BY display_order, name
        ''')
        homepage_categories = cursor.fetchall()
    except:
        homepage_categories = []
    
    # Lấy popup notification
    try:
        cursor.execute("SELECT * FROM popup_notification WHERE enabled = 1 ORDER BY id DESC LIMIT 1")
        popup_notification = cursor.fetchone()
    except:
        popup_notification = None
    
    conn.close()
    
    # Lấy header data
    header_data = get_header_data()
    
    return render_template('index.html', 
                         main_banners=main_banners,
                         right_banners=right_banners, 
                         promotion_banners=promotion_banners,
                         deal_banners=deal_banners,
                         left_vertical_banner=left_vertical_banner,
                         right_vertical_banner=right_vertical_banner,
                         after_viewed_left=after_viewed_left,
                         after_viewed_right=after_viewed_right,
                         products=products, 
                         pc_products=pc_products,
                         laptop_products=laptop_products,
                         monitor_products=monitor_products,
                         categories=categories,
                         homepage_categories=homepage_categories,
                         popup_notification=popup_notification,
                         sections_data=sections_data,
                         inline_banners=inline_banners,
                         **header_data)

@app.route('/products')
def products():
    """Trang danh sách sản phẩm với filters"""
    category_id = request.args.get('category', type=int)
    search = request.args.get('search', '')
    
    # Lấy các filter parameters
    brand = request.args.get('brand', '')
    price = request.args.get('price', '')
    cpu = request.args.get('cpu', '')
    gpu = request.args.get('gpu', '')
    size = request.args.get('size', '')
    refresh = request.args.get('refresh', '')
    usage = request.args.get('usage', '')
    filter_type = request.args.get('type', '')
    component = request.args.get('component', '')
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    query = '''
        SELECT p.*, c.name as category_name 
        FROM products p 
        LEFT JOIN categories c ON p.category_id = c.id 
        WHERE 1=1
    '''
    params = []
    
    if category_id:
        query += " AND p.category_id = ?"
        params.append(category_id)
    
    if search:
        query += " AND (p.name LIKE ? OR p.description LIKE ?)"
        params.extend([f'%{search}%', f'%{search}%'])
    
    # Filter theo brand (thương hiệu)
    if brand:
        query += " AND p.name LIKE ?"
        params.append(f'%{brand}%')
    
    # Filter theo price (giá bán)
    if price:
        if 'Dưới' in price or 'duoi' in price.lower():
            # Dưới 15 triệu, Dưới 20 triệu
            amount = 15000000 if '15' in price else 20000000
            query += " AND p.price < ?"
            params.append(amount)
        elif 'Trên' in price or 'tren' in price.lower():
            # Trên 20 triệu, Trên 50 triệu
            amount = 20000000 if '20' in price else 50000000
            query += " AND p.price > ?"
            params.append(amount)
        elif 'đến' in price or 'den' in price.lower():
            # Từ 15 đến 20 triệu, 20-30 triệu
            if '15' in price and '20' in price:
                query += " AND p.price BETWEEN ? AND ?"
                params.extend([15000000, 20000000])
            elif '20' in price and '30' in price:
                query += " AND p.price BETWEEN ? AND ?"
                params.extend([20000000, 30000000])
            elif '30' in price and '50' in price:
                query += " AND p.price BETWEEN ? AND ?"
                params.extend([30000000, 50000000])
    
    # Filter theo CPU
    if cpu:
        query += " AND (p.name LIKE ? OR p.description LIKE ?)"
        params.extend([f'%{cpu}%', f'%{cpu}%'])
    
    # Filter theo GPU
    if gpu:
        query += " AND (p.name LIKE ? OR p.description LIKE ?)"
        params.extend([f'%{gpu}%', f'%{gpu}%'])
    
    # Filter theo kích thước màn hình
    if size:
        query += " AND (p.name LIKE ? OR p.description LIKE ?)"
        params.extend([f'%{size}%', f'%{size}%'])
    
    # Filter theo tần số quét
    if refresh:
        query += " AND (p.name LIKE ? OR p.description LIKE ?)"
        params.extend([f'%{refresh}%', f'%{refresh}%'])
    
    # Filter theo nhu cầu sử dụng
    if usage:
        query += " AND (p.name LIKE ? OR p.description LIKE ?)"
        params.extend([f'%{usage}%', f'%{usage}%'])
    
    # Filter theo loại (switch, kết nối, gaming/văn phòng)
    if filter_type:
        query += " AND (p.name LIKE ? OR p.description LIKE ?)"
        params.extend([f'%{filter_type}%', f'%{filter_type}%'])
    
    # Filter theo linh phụ kiện
    if component:
        query += " AND (p.name LIKE ? OR p.description LIKE ?)"
        params.extend([f'%{component}%', f'%{component}%'])
    
    query += " ORDER BY p.created_at DESC"
    
    cursor.execute(query, params)
    products_list = cursor.fetchall()
    
    cursor.execute("SELECT * FROM categories")
    categories = cursor.fetchall()
    
    # Lấy tên danh mục được chọn
    selected_category_name = None
    if category_id:
        cursor.execute("SELECT name FROM categories WHERE id = ?", (category_id,))
        cat = cursor.fetchone()
        if cat:
            selected_category_name = cat[0]
    
    conn.close()
    
    # Tạo filter info để hiển thị
    active_filters = {}
    if brand:
        active_filters['Thương hiệu'] = brand
    if price:
        active_filters['Giá'] = price
    if cpu:
        active_filters['CPU'] = cpu
    if gpu:
        active_filters['GPU'] = gpu
    if size:
        active_filters['Kích thước'] = size
    if refresh:
        active_filters['Tần số quét'] = refresh
    if usage:
        active_filters['Nhu cầu'] = usage
    if filter_type:
        active_filters['Loại'] = filter_type
    if component:
        active_filters['Linh kiện'] = component
    
    return render_template('products.html', 
                         products=products_list, 
                         categories=categories, 
                         selected_category=category_id, 
                         selected_category_name=selected_category_name, 
                         search=search,
                         active_filters=active_filters)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    """Chi tiết sản phẩm"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT p.*, c.name as category_name 
        FROM products p 
        LEFT JOIN categories c ON p.category_id = c.id 
        WHERE p.id = ?
    ''', (product_id,))
    product = cursor.fetchone()
    
    if not product:
        flash('Không tìm thấy sản phẩm!', 'error')
        return redirect(url_for('products'))
    
    # Lấy sản phẩm mua kèm
    cursor.execute('''
        SELECT p.*, c.name as category_name, pb.bundle_price, pb.bundle_discount, pb.id as bundle_id
        FROM product_bundles pb
        JOIN products p ON pb.bundle_product_id = p.id
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE pb.product_id = ?
        ORDER BY pb.display_order, pb.created_at
    ''', (product_id,))
    bundle_products = cursor.fetchall()
    print(f"DEBUG: Product {product_id} has {len(bundle_products)} bundle products")
    if bundle_products:
        for b in bundle_products:
            print(f"  - Bundle: {b[1]} (Price: {b[9]}, Discount: {b[10]}%)")
    
    # Lấy sản phẩm tương tự (cùng danh mục)
    cursor.execute('''
        SELECT p.*, c.name as category_name 
        FROM products p 
        LEFT JOIN categories c ON p.category_id = c.id 
        WHERE p.category_id = ? AND p.id != ? 
        ORDER BY RANDOM() 
        LIMIT 4
    ''', (product[5], product_id))
    related_products = cursor.fetchall()
    
    conn.close()
    
    return render_template('product_detail.html', 
                         product=product, 
                         bundle_products=bundle_products,
                         related_products=related_products)

@app.route('/register', methods=['GET', 'POST'])
@limiter.limit("3 per hour")  # Rate limit: 3 registrations per hour
def register():
    """Đăng ký tài khoản"""
    if request.method == 'POST':
        username = sanitize_input(request.form['username'])
        email = sanitize_input(request.form['email'])
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        # Validate input
        if not username or len(username) < 3 or len(username) > 50:
            flash('Tên đăng nhập phải từ 3-50 ký tự!', 'error')
            return render_template('register.html')
        
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            flash('Tên đăng nhập chỉ được chứa chữ, số và dấu gạch dưới!', 'error')
            return render_template('register.html')
        
        if not validate_email(email):
            flash('Email không hợp lệ!', 'error')
            return render_template('register.html')
        
        # Validate password strength
        is_valid, msg = validate_password(password)
        if not is_valid:
            flash(msg, 'error')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Mật khẩu xác nhận không khớp!', 'error')
            return render_template('register.html')
        
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        
        # Kiểm tra username và email đã tồn tại
        cursor.execute("SELECT id FROM users WHERE username = ? OR email = ?", (username, email))
        existing_user = cursor.fetchone()
        
        if existing_user:
            flash('Đăng ký không thành công. Vui lòng thử thông tin khác!', 'error')
            conn.close()
            return render_template('register.html')
        
        # Tạo tài khoản mới
        hashed_password = generate_password_hash(password)
        cursor.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                      (username, email, hashed_password))
        conn.commit()
        conn.close()
        
        flash('Đăng ký thành công! Vui lòng đăng nhập.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
@limiter.limit("5 per minute")  # Rate limit: 5 login attempts per minute
def login():
    """Đăng nhập"""
    # Lấy URL để redirect về sau khi login
    next_page = request.args.get('next') or request.form.get('next')
    
    if request.method == 'POST':
        username = sanitize_input(request.form['username'])
        password = request.form['password']
        
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, password, is_admin FROM users WHERE username = ? OR email = ?", 
                      (username, username))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password_hash(user[2], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['is_admin'] = user[3]
            session.permanent = True
            flash(f'Chào mừng {user[1]}!', 'success')
            
            # Redirect về trang trước đó hoặc trang chủ
            if next_page and next_page.startswith('/'):
                return redirect(next_page)
            return redirect(url_for('index'))
        else:
            flash('Thông tin đăng nhập không chính xác!', 'error')
    
    return render_template('login.html', next=next_page)

@app.route('/logout')
def logout():
    """Đăng xuất"""
    session.clear()
    flash('Đã đăng xuất thành công!', 'success')
    return redirect(url_for('index'))

# ============ OAUTH SOCIAL LOGIN ============

@app.route('/login/google')
def login_google():
    """Đăng nhập bằng Google"""
    if not app.config.get('GOOGLE_CLIENT_ID'):
        flash('Đăng nhập Google chưa được cấu hình!', 'error')
        return redirect(url_for('login'))
    
    redirect_uri = url_for('google_callback', _external=True)
    return google.authorize_redirect(redirect_uri)

@app.route('/auth/google/callback')
def google_callback():
    """Callback sau khi đăng nhập Google"""
    try:
        token = google.authorize_access_token()
        user_info = token.get('userinfo')
        
        if not user_info:
            flash('Không thể lấy thông tin từ Google!', 'error')
            return redirect(url_for('login'))
        
        # Lấy thông tin từ Google
        email = user_info.get('email')
        name = user_info.get('name')
        google_id = user_info.get('sub')
        
        if not email or not google_id:
            flash('Thông tin tài khoản Google không đầy đủ!', 'error')
            return redirect(url_for('login'))
        
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        
        # Kiểm tra user đã tồn tại chưa (theo email)
        cursor.execute("SELECT id, username, is_admin FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        
        if user:
            # User đã tồn tại, cập nhật oauth_provider và oauth_id nếu chưa có
            cursor.execute("""
                UPDATE users 
                SET oauth_provider = 'google', oauth_id = ?, full_name = ?
                WHERE email = ?
            """, (google_id, name, email))
            conn.commit()
            user_id = user[0]
            username = user[1]
            is_admin = user[2]
        else:
            # Tạo user mới từ Google
            username = email.split('@')[0]  # Lấy phần trước @ làm username
            
            # Kiểm tra username đã tồn tại chưa, nếu có thì thêm số
            cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
            if cursor.fetchone():
                import random
                username = f"{username}{random.randint(1000, 9999)}"
            
            cursor.execute("""
                INSERT INTO users (username, email, password, oauth_provider, oauth_id, full_name)
                VALUES (?, ?, '', 'google', ?, ?)
            """, (username, email, google_id, name))
            conn.commit()
            user_id = cursor.lastrowid
            is_admin = 0
        
        conn.close()
        
        # Lưu session
        session['user_id'] = user_id
        session['username'] = username
        session['is_admin'] = is_admin
        session.permanent = True
        
        flash(f'Chào mừng {name}!', 'success')
        return redirect(url_for('index'))
        
    except Exception as e:
        print(f"Google OAuth error: {e}")
        flash('Đăng nhập Google thất bại. Vui lòng thử lại!', 'error')
        return redirect(url_for('login'))

@app.route('/login/facebook')
def login_facebook():
    """Đăng nhập bằng Facebook"""
    if not app.config.get('FACEBOOK_CLIENT_ID'):
        flash('Đăng nhập Facebook chưa được cấu hình!', 'error')
        return redirect(url_for('login'))
    
    redirect_uri = url_for('facebook_callback', _external=True)
    return facebook.authorize_redirect(redirect_uri)

@app.route('/auth/facebook/callback')
def facebook_callback():
    """Callback sau khi đăng nhập Facebook"""
    try:
        token = facebook.authorize_access_token()
        
        # Lấy thông tin user từ Facebook Graph API
        resp = facebook.get('me?fields=id,name,email')
        user_info = resp.json()
        
        if not user_info:
            flash('Không thể lấy thông tin từ Facebook!', 'error')
            return redirect(url_for('login'))
        
        # Lấy thông tin từ Facebook
        email = user_info.get('email')
        name = user_info.get('name')
        facebook_id = user_info.get('id')
        
        if not email or not facebook_id:
            flash('Thông tin tài khoản Facebook không đầy đủ! Vui lòng cấp quyền email.', 'error')
            return redirect(url_for('login'))
        
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        
        # Kiểm tra user đã tồn tại chưa (theo email)
        cursor.execute("SELECT id, username, is_admin FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        
        if user:
            # User đã tồn tại, cập nhật oauth_provider và oauth_id nếu chưa có
            cursor.execute("""
                UPDATE users 
                SET oauth_provider = 'facebook', oauth_id = ?, full_name = ?
                WHERE email = ?
            """, (facebook_id, name, email))
            conn.commit()
            user_id = user[0]
            username = user[1]
            is_admin = user[2]
        else:
            # Tạo user mới từ Facebook
            username = email.split('@')[0]  # Lấy phần trước @ làm username
            
            # Kiểm tra username đã tồn tại chưa, nếu có thì thêm số
            cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
            if cursor.fetchone():
                import random
                username = f"{username}{random.randint(1000, 9999)}"
            
            cursor.execute("""
                INSERT INTO users (username, email, password, oauth_provider, oauth_id, full_name)
                VALUES (?, ?, '', 'facebook', ?, ?)
            """, (username, email, facebook_id, name))
            conn.commit()
            user_id = cursor.lastrowid
            is_admin = 0
        
        conn.close()
        
        # Lưu session
        session['user_id'] = user_id
        session['username'] = username
        session['is_admin'] = is_admin
        session.permanent = True
        
        flash(f'Chào mừng {name}!', 'success')
        return redirect(url_for('index'))
        
    except Exception as e:
        print(f"Facebook OAuth error: {e}")
        flash('Đăng nhập Facebook thất bại. Vui lòng thử lại!', 'error')
        return redirect(url_for('login'))

@app.route('/profile')
@login_required
def profile():
    """Trang hồ sơ người dùng"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Lấy thông tin user
    cursor.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],))
    user = cursor.fetchone()
    
    # Lấy số lượng đơn hàng
    cursor.execute("SELECT COUNT(*) FROM orders WHERE user_id = ?", (session['user_id'],))
    order_count = cursor.fetchone()[0]
    
    # Lấy số sản phẩm trong wishlist
    cursor.execute("SELECT COUNT(*) FROM wishlist WHERE user_id = ?", (session['user_id'],))
    wishlist_count = cursor.fetchone()[0]
    
    # Lấy tổng tiền đã chi
    cursor.execute("SELECT COALESCE(SUM(total), 0) FROM orders WHERE user_id = ? AND status != 'cancelled'", 
                   (session['user_id'],))
    total_spent = cursor.fetchone()[0]
    
    conn.close()
    
    return render_template('profile.html', 
                         user=user, 
                         order_count=order_count,
                         wishlist_count=wishlist_count,
                         total_spent=total_spent)

@app.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Chỉnh sửa hồ sơ"""
    if request.method == 'POST':
        full_name = sanitize_input(request.form.get('full_name', '').strip())
        phone = sanitize_input(request.form.get('phone', '').strip())
        address = sanitize_input(request.form.get('address', '').strip())
        birthday = request.form.get('birthday', '').strip()
        gender = sanitize_input(request.form.get('gender', '').strip())
        
        # Validate phone
        if phone and not validate_phone(phone):
            flash('Số điện thoại không hợp lệ!', 'error')
            return redirect(url_for('edit_profile'))
        
        # Validate name length
        if full_name and len(full_name) > 100:
            flash('Tên quá dài!', 'error')
            return redirect(url_for('edit_profile'))
        
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users 
            SET full_name = ?, phone = ?, address = ?, birthday = ?, gender = ?
            WHERE id = ?
        ''', (full_name, phone, address, birthday, gender, session['user_id']))
        
        conn.commit()
        conn.close()
        
        flash('Cập nhật hồ sơ thành công!', 'success')
        return redirect(url_for('profile'))
    
    # GET request - hiển thị form
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],))
    user = cursor.fetchone()
    conn.close()
    
    return render_template('edit_profile.html', user=user)

@app.route('/profile/change-password', methods=['POST'])
@login_required
@limiter.limit("5 per hour")
def change_password():
    """Đổi mật khẩu"""
    current_password = request.form.get('current_password', '')
    new_password = request.form.get('new_password', '')
    confirm_password = request.form.get('confirm_password', '')
    
    if new_password != confirm_password:
        flash('Mật khẩu mới không khớp!', 'error')
        return redirect(url_for('profile'))
    
    # Validate new password strength
    is_valid, msg = validate_password(new_password)
    if not is_valid:
        flash(msg, 'error')
        return redirect(url_for('profile'))
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT password FROM users WHERE id = ?", (session['user_id'],))
    user = cursor.fetchone()
    
    if not check_password_hash(user[0], current_password):
        flash('Mật khẩu hiện tại không đúng!', 'error')
        conn.close()
        return redirect(url_for('profile'))
    
    # Cập nhật mật khẩu mới
    hashed_password = generate_password_hash(new_password)
    cursor.execute("UPDATE users SET password = ? WHERE id = ?", 
                   (hashed_password, session['user_id']))
    
    conn.commit()
    conn.close()
    
    flash('Đổi mật khẩu thành công!', 'success')
    return redirect(url_for('profile'))

# ============ TRANG NỘI DUNG ============

@app.route('/page/<slug>')
def page_detail(slug):
    """Hiển thị trang nội dung theo slug"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, slug, title, content, meta_description, created_at, updated_at
        FROM pages
        WHERE slug = ? AND is_active = 1
    ''', (slug,))
    page = cursor.fetchone()
    conn.close()
    
    if not page:
        flash('Không tìm thấy trang!', 'error')
        return redirect(url_for('index'))
    
    return render_template('page_detail.html', page=page)

@app.route('/add_to_cart/<int:product_id>')
@login_required
def add_to_cart(product_id):
    """Thêm sản phẩm vào giỏ hàng"""
    quantity = request.args.get('quantity', 1, type=int)
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Kiểm tra sản phẩm tồn tại và còn hàng
    cursor.execute("SELECT stock FROM products WHERE id = ?", (product_id,))
    product = cursor.fetchone()
    
    if not product or product[0] < quantity:
        flash('Sản phẩm không còn đủ hàng!', 'error')
        return redirect(request.referrer or url_for('products'))
    
    # Kiểm tra sản phẩm đã có trong giỏ hàng chưa
    cursor.execute("SELECT id, quantity FROM cart WHERE user_id = ? AND product_id = ?", 
                  (session['user_id'], product_id))
    cart_item = cursor.fetchone()
    
    if cart_item:
        # Cập nhật số lượng
        new_quantity = cart_item[1] + quantity
        cursor.execute("UPDATE cart SET quantity = ? WHERE id = ?", (new_quantity, cart_item[0]))
    else:
        # Thêm mới
        cursor.execute("INSERT INTO cart (user_id, product_id, quantity) VALUES (?, ?, ?)",
                      (session['user_id'], product_id, quantity))
    
    conn.commit()
    conn.close()
    
    flash('Đã thêm sản phẩm vào giỏ hàng!', 'success')
    return redirect(request.referrer or url_for('products'))

@app.route('/cart')
@login_required
def cart():
    """Xem giỏ hàng"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT c.id, c.quantity, p.id, p.name, p.price, p.image, (c.quantity * p.price) as total
        FROM cart c
        JOIN products p ON c.product_id = p.id
        WHERE c.user_id = ?
    ''', (session['user_id'],))
    
    cart_items = cursor.fetchall()
    total_amount = sum(item[6] for item in cart_items)
    
    conn.close()
    
    return render_template('cart.html', cart_items=cart_items, total_amount=total_amount)

@app.route('/update_cart/<int:cart_id>', methods=['POST'])
@login_required
def update_cart(cart_id):
    """Cập nhật số lượng trong giỏ hàng"""
    quantity = request.form.get('quantity', 1, type=int)
    
    # Validate quantity
    if quantity < 0 or quantity > 100:
        flash('Số lượng không hợp lệ!', 'error')
        return redirect(url_for('cart'))
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    if quantity == 0:
        cursor.execute("DELETE FROM cart WHERE id = ? AND user_id = ?", (cart_id, session['user_id']))
        flash('Đã xóa sản phẩm khỏi giỏ hàng!', 'success')
    else:
        cursor.execute("UPDATE cart SET quantity = ? WHERE id = ? AND user_id = ?", 
                      (quantity, cart_id, session['user_id']))
        flash('Đã cập nhật giỏ hàng!', 'success')
    
    conn.commit()
    conn.close()
    
    return redirect(url_for('cart'))

@app.route('/remove_from_cart/<int:cart_id>', methods=['POST'])
@login_required
def remove_from_cart(cart_id):
    """Xóa sản phẩm khỏi giỏ hàng"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM cart WHERE id = ? AND user_id = ?", (cart_id, session['user_id']))
    conn.commit()
    conn.close()
    flash('Đã xóa sản phẩm khỏi giỏ hàng!', 'success')
    return redirect(url_for('cart'))

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
@limiter.limit("10 per hour")
def checkout():
    """Trang thanh toán với nhiều phương thức"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    if request.method == 'POST':
        # Xử lý đặt hàng
        payment_method_id = request.form.get('payment_method_id', type=int)
        customer_name = sanitize_input(request.form.get('customer_name'))
        phone = sanitize_input(request.form.get('phone'))
        email = sanitize_input(request.form.get('email'))
        address = sanitize_input(request.form.get('address'))
        city = sanitize_input(request.form.get('city'))
        district = sanitize_input(request.form.get('district'))
        ward = sanitize_input(request.form.get('ward'))
        notes = sanitize_input(request.form.get('notes', ''))
        
        # Validate inputs
        if not customer_name or len(customer_name) < 2:
            flash('Vui lòng nhập tên đầy đủ!', 'error')
            conn.close()
            return redirect(url_for('checkout'))
        
        if not validate_phone(phone):
            flash('Số điện thoại không hợp lệ!', 'error')
            conn.close()
            return redirect(url_for('checkout'))
        
        if not validate_email(email):
            flash('Email không hợp lệ!', 'error')
            conn.close()
            return redirect(url_for('checkout'))
        
        if not address or not city or not district:
            flash('Vui lòng nhập đầy đủ địa chỉ!', 'error')
            conn.close()
            return redirect(url_for('checkout'))
        
        # Lấy items đã chọn từ query params (nếu có)
        selected_items = request.args.get('items', '')
        
        if selected_items:
            # Thanh toán chỉ những items đã chọn - validate item_ids
            try:
                item_ids = [int(x) for x in selected_items.split(',') if x.strip()]
                if not item_ids:
                    raise ValueError("No valid items")
            except (ValueError, TypeError):
                flash('Dữ liệu không hợp lệ!', 'error')
                conn.close()
                return redirect(url_for('cart'))
            
            placeholders = ','.join('?' * len(item_ids))
            query = f'''
                SELECT c.id, c.product_id, c.quantity, p.price, p.stock, p.name, p.image
                FROM cart c
                JOIN products p ON c.product_id = p.id
                WHERE c.user_id = ? AND c.id IN ({placeholders})
            '''
            cursor.execute(query, [session['user_id']] + item_ids)
        else:
            # Thanh toán toàn bộ giỏ hàng
            cursor.execute('''
                SELECT c.id, c.product_id, c.quantity, p.price, p.stock, p.name, p.image
                FROM cart c
                JOIN products p ON c.product_id = p.id
                WHERE c.user_id = ?
            ''', (session['user_id'],))
        
        cart_items = cursor.fetchall()
        
        if not cart_items:
            flash('Không có sản phẩm nào để thanh toán!', 'error')
            return redirect(url_for('cart'))
        
        # Kiểm tra tồn kho
        for item in cart_items:
            if item[4] < item[2]:  # stock < quantity
                flash(f'Sản phẩm "{item[5]}" không còn đủ hàng!', 'error')
                return redirect(url_for('cart'))
        
        # Tính tổng tiền
        subtotal = sum(item[2] * item[3] for item in cart_items)
        shipping = 0 if subtotal >= 500000 else 30000
        total_amount = subtotal + shipping
        
        # Tạo đơn hàng
        full_address = f"{address}, {ward}, {district}, {city}"
        cursor.execute("""
            INSERT INTO orders (user_id, total, status, customer_name, phone, email, address, notes)
            VALUES (?, ?, 'pending', ?, ?, ?, ?, ?)
        """, (session['user_id'], total_amount, customer_name, phone, email, full_address, notes))
        order_id = cursor.lastrowid
        
        # Thêm chi tiết đơn hàng và cập nhật kho
        for item in cart_items:
            cursor.execute("""
                INSERT INTO order_items (order_id, product_id, quantity, price) 
                VALUES (?, ?, ?, ?)
            """, (order_id, item[1], item[2], item[3]))
            cursor.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (item[2], item[1]))
        
        # Xử lý thanh toán
        payment_status = 'pending'
        transaction_code = None
        
        # Xử lý upload ảnh chuyển khoản (nếu có)
        payment_proof = None
        if 'payment_proof' in request.files:
            file = request.files['payment_proof']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"payment_{order_id}_{timestamp}_{filename}"
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                payment_proof = filename
                payment_status = 'waiting_confirmation'  # Đợi admin xác nhận
        
        # Lưu thông tin thanh toán
        cursor.execute("""
            INSERT INTO order_payments (order_id, payment_method_id, payment_status, payment_proof, notes)
            VALUES (?, ?, ?, ?, ?)
        """, (order_id, payment_method_id, payment_status, payment_proof, f"Nội dung CK: DH{order_id} {phone}"))
        
        # Xóa items đã thanh toán khỏi giỏ hàng
        if selected_items:
            delete_query = f"DELETE FROM cart WHERE user_id = ? AND id IN ({placeholders})"
            cursor.execute(delete_query, [session['user_id']] + item_ids)
        else:
            cursor.execute("DELETE FROM cart WHERE user_id = ?", (session['user_id'],))
        
        conn.commit()
        conn.close()
        
        flash('Đặt hàng thành công!', 'success')
        return redirect(url_for('order_success', order_id=order_id))
    
    # GET request - Hiển thị trang checkout
    selected_items = request.args.get('items', '')
    
    if selected_items:
        # Lấy items đã chọn - validate
        try:
            item_ids = [int(x) for x in selected_items.split(',') if x.strip()]
            if not item_ids:
                raise ValueError("No valid items")
        except (ValueError, TypeError):
            flash('Dữ liệu không hợp lệ!', 'error')
            conn.close()
            return redirect(url_for('cart'))
        
        placeholders = ','.join('?' * len(item_ids))
        query = f'''
            SELECT c.id, c.quantity, p.id, p.name, p.price, p.image, (c.quantity * p.price) as total
            FROM cart c
            JOIN products p ON c.product_id = p.id
            WHERE c.user_id = ? AND c.id IN ({placeholders})
        '''
        cursor.execute(query, [session['user_id']] + item_ids)
    else:
        # Lấy toàn bộ giỏ hàng
        cursor.execute('''
            SELECT c.id, c.quantity, p.id, p.name, p.price, p.image, (c.quantity * p.price) as total
            FROM cart c
            JOIN products p ON c.product_id = p.id
            WHERE c.user_id = ?
        ''', (session['user_id'],))
    
    cart_items = cursor.fetchall()
    
    if not cart_items:
        flash('Không có sản phẩm nào để thanh toán!', 'error')
        conn.close()
        return redirect(url_for('cart'))
    
    # Tính tổng tiền
    subtotal = sum(item[6] for item in cart_items)
    shipping = 0 if subtotal >= 500000 else 30000
    total = subtotal + shipping
    
    # Lấy danh sách phương thức thanh toán
    cursor.execute("SELECT * FROM payment_settings WHERE is_enabled = 1 ORDER BY id")
    payment_methods = cursor.fetchall()
    
    conn.close()
    
    return render_template('checkout.html', 
                         cart_items=cart_items, 
                         subtotal=subtotal,
                         shipping=shipping,
                         total=total,
                         payment_methods=payment_methods)

@app.route('/order_success/<int:order_id>')
@login_required
def order_success(order_id):
    """Trang thành công sau khi đặt hàng"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM orders WHERE id = ? AND user_id = ?", (order_id, session['user_id']))
    order = cursor.fetchone()
    
    if not order:
        flash('Không tìm thấy đơn hàng!', 'error')
        return redirect(url_for('index'))
    
    conn.close()
    return render_template('order_success.html', order=order)

@app.route('/orders')
def orders():
    """Trang tra cứu đơn hàng"""
    if 'user_id' not in session:
        # Nếu chưa đăng nhập, hiển thị form tra cứu bằng SĐT
        return render_template('order_tracking.html')
    
    # Nếu đã đăng nhập, hiển thị danh sách đơn hàng của user
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT o.*, 
               (SELECT COUNT(*) FROM order_items WHERE order_id = o.id) as item_count
        FROM orders o
        WHERE o.user_id = ?
        ORDER BY o.created_at DESC
    ''', (session['user_id'],))
    
    orders = cursor.fetchall()
    conn.close()
    
    return render_template('order_tracking.html', orders=orders)

@app.route('/orders/track', methods=['POST'])
@limiter.limit("10 per minute")
def track_order():
    """Tra cứu đơn hàng bằng số điện thoại và email"""
    phone = sanitize_input(request.form.get('phone', '').strip())
    email = sanitize_input(request.form.get('email', '').strip())
    
    if not phone:
        flash('Vui lòng nhập số điện thoại!', 'error')
        return redirect(url_for('orders'))
    
    if not email:
        flash('Vui lòng nhập email để xác thực!', 'error')
        return redirect(url_for('orders'))
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Yêu cầu cả SĐT và Email khớp để bảo mật
    cursor.execute('''
        SELECT o.*, 
               (SELECT COUNT(*) FROM order_items WHERE order_id = o.id) as item_count
        FROM orders o
        WHERE o.phone = ? AND o.email = ?
        ORDER BY o.created_at DESC
    ''', (phone, email))
    
    orders = cursor.fetchall()
    conn.close()
    
    if not orders:
        flash('Không tìm thấy đơn hàng! Vui lòng kiểm tra lại số điện thoại và email.', 'warning')
    
    return render_template('order_tracking.html', orders=orders, search_phone=phone, search_email=email)

@app.route('/orders/<int:order_id>')
def order_detail(order_id):
    """Chi tiết đơn hàng"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Lấy thông tin đơn hàng
    cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
    order = cursor.fetchone()
    
    if not order:
        flash('Không tìm thấy đơn hàng!', 'error')
        conn.close()
        return redirect(url_for('orders'))
    
    # Kiểm tra quyền xem - chỉ user sở hữu đơn hàng mới được xem
    if 'user_id' in session:
        if order[1] != session['user_id']:  # order[1] là user_id
            flash('Bạn không có quyền xem đơn hàng này!', 'error')
            conn.close()
            return redirect(url_for('orders'))
    
    # Lấy chi tiết sản phẩm trong đơn hàng
    cursor.execute('''
        SELECT oi.*, p.name, p.image
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        WHERE oi.order_id = ?
    ''', (order_id,))
    
    order_items = cursor.fetchall()
    conn.close()
    
    return render_template('order_detail.html', order=order, order_items=order_items)

# ============ WISHLIST ROUTES ============

@app.route('/wishlist')
@login_required
def wishlist():
    """Trang danh sách yêu thích"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT p.*, w.added_at 
        FROM wishlist w
        JOIN products p ON w.product_id = p.id
        WHERE w.user_id = ?
        ORDER BY w.added_at DESC
    ''', (session['user_id'],))
    
    wishlist_items = cursor.fetchall()
    conn.close()
    
    return render_template('wishlist.html', wishlist_items=wishlist_items)

@app.route('/wishlist/add/<int:product_id>', methods=['POST'])
@login_required
@limiter.limit("20 per minute")
def add_to_wishlist(product_id):
    """Thêm sản phẩm vào wishlist"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute('INSERT INTO wishlist (user_id, product_id) VALUES (?, ?)',
                      (session['user_id'], product_id))
        conn.commit()
        return jsonify({'success': True, 'message': 'Đã thêm vào yêu thích'})
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': 'Sản phẩm đã có trong danh sách yêu thích'})
    finally:
        conn.close()

@app.route('/wishlist/remove/<int:product_id>', methods=['POST'])
@login_required
def remove_from_wishlist(product_id):
    """Xóa sản phẩm khỏi wishlist"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM wishlist WHERE user_id = ? AND product_id = ?',
                  (session['user_id'], product_id))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Đã xóa khỏi yêu thích'})

@app.route('/wishlist/check/<int:product_id>')
@login_required
def check_wishlist(product_id):
    """Kiểm tra sản phẩm có trong wishlist không"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT id FROM wishlist WHERE user_id = ? AND product_id = ?',
                  (session['user_id'], product_id))
    exists = cursor.fetchone() is not None
    conn.close()
    
    return jsonify({'in_wishlist': exists})

# ============ CART API ============

@app.route('/api/cart/count')
def cart_count_api():
    """API lấy số lượng sản phẩm trong giỏ hàng"""
    if 'user_id' not in session:
        return jsonify({'count': 0})
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    cursor.execute("SELECT COALESCE(SUM(quantity), 0) FROM cart WHERE user_id = ?", 
                   (session['user_id'],))
    count = cursor.fetchone()[0]
    conn.close()
    
    return jsonify({'count': count})

# Đăng ký các route chat sau khi tất cả các route đã được định nghĩa
register_chat_routes(app)

if __name__ == '__main__':
    init_db()
    debug_mode = os.environ.get('FLASK_ENV') != 'production'
    app.run(debug=debug_mode, host='0.0.0.0', port=5000)

