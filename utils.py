import os
import sqlite3
from functools import wraps
from flask import session, redirect, url_for, flash, request
from werkzeug.utils import secure_filename
import re
from datetime import datetime
import hashlib

def allowed_file(filename):
    """Kiểm tra file có được phép upload không"""
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def secure_upload_filename(filename):
    """Tạo tên file an toàn cho upload"""
    if not filename:
        return None
    
    # Lấy extension
    if '.' in filename:
        name, ext = filename.rsplit('.', 1)
        ext = ext.lower()
    else:
        name, ext = filename, ''
    
    # Tạo tên file an toàn
    secure_name = secure_filename(name)
    
    # Thêm timestamp để tránh trùng lặp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    if ext:
        return f"{secure_name}_{timestamp}.{ext}"
    return f"{secure_name}_{timestamp}"

def format_currency(amount):
    """Format số tiền theo định dạng Việt Nam"""
    try:
        return "{:,.0f}".format(float(amount))
    except (ValueError, TypeError):
        return "0"

def format_datetime(dt):
    """Format datetime cho hiển thị"""
    if isinstance(dt, str):
        try:
            dt = datetime.fromisoformat(dt.replace('Z', '+00:00'))
        except (ValueError, AttributeError):
            return dt
    
    if isinstance(dt, datetime):
        return dt.strftime('%d/%m/%Y %H:%M')
    return str(dt)

def validate_email(email):
    """Validate email address"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    """Validate số điện thoại Việt Nam"""
    # Loại bỏ spaces, dashes, và dấu ngoặc
    phone = re.sub(r'[\s\-\(\)]', '', phone)
    
    # Pattern cho số điện thoại VN (10-11 số, bắt đầu bằng 0 hoặc +84)
    patterns = [
        r'^0[3|5|7|8|9]\d{8}$',  # 10 số bắt đầu 03,05,07,08,09
        r'^\+84[3|5|7|8|9]\d{8}$'  # +84 followed by 9 digits
    ]
    
    return any(re.match(pattern, phone) for pattern in patterns)

def generate_order_number():
    """Tạo số đơn hàng unique"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_suffix = hashlib.md5(str(datetime.now().microsecond).encode()).hexdigest()[:4]
    return f"ORD{timestamp}{random_suffix.upper()}"

def calculate_shipping_fee(total_amount, user_type='regular'):
    """Tính phí vận chuyển"""
    FREE_SHIPPING_THRESHOLD = 500000  # 500k
    SHIPPING_FEE = 30000  # 30k
    
    if total_amount >= FREE_SHIPPING_THRESHOLD:
        return 0
    
    # VIP users get discounted shipping
    if user_type == 'vip':
        return SHIPPING_FEE * 0.5
    
    return SHIPPING_FEE

def get_product_status(stock):
    """Lấy trạng thái sản phẩm dựa vào tồn kho"""
    if stock <= 0:
        return 'out_of_stock', 'Hết hàng', 'danger'
    elif stock <= 5:
        return 'low_stock', 'Sắp hết', 'warning'
    else:
        return 'in_stock', 'Còn hàng', 'success'

def paginate_query(query_func, page=1, per_page=10, **kwargs):
    """Phân trang cho query"""
    offset = (page - 1) * per_page
    
    # Execute query with limit and offset
    items = query_func(limit=per_page, offset=offset, **kwargs)
    
    # Get total count (you'll need to implement this in your query functions)
    total = query_func(count_only=True, **kwargs)
    
    has_prev = page > 1
    has_next = offset + per_page < total
    
    return {
        'items': items,
        'page': page,
        'per_page': per_page,
        'total': total,
        'pages': (total + per_page - 1) // per_page,
        'has_prev': has_prev,
        'has_next': has_next,
        'prev_num': page - 1 if has_prev else None,
        'next_num': page + 1 if has_next else None
    }

class DatabaseManager:
    """Helper class để quản lý database operations"""
    
    @staticmethod
    def get_connection(db_path='shop.db'):
        """Tạo connection đến database"""
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        return conn
    
    @staticmethod
    def execute_query(query, params=(), db_path='shop.db', fetch=None):
        """Execute query và return results"""
        conn = DatabaseManager.get_connection(db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute(query, params)
            
            if fetch == 'one':
                result = cursor.fetchone()
            elif fetch == 'all':
                result = cursor.fetchall()
            else:
                result = cursor.rowcount
            
            conn.commit()
            return result
        
        except sqlite3.Error as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    @staticmethod
    def execute_many(query, params_list, db_path='shop.db'):
        """Execute multiple queries with different parameters"""
        conn = DatabaseManager.get_connection(db_path)
        cursor = conn.cursor()
        
        try:
            cursor.executemany(query, params_list)
            conn.commit()
            return cursor.rowcount
        except sqlite3.Error as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

def admin_required(f):
    """Decorator kiểm tra quyền admin"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Vui lòng đăng nhập!', 'warning')
            return redirect(url_for('login'))
        
        # Check if user is admin
        query = "SELECT is_admin FROM users WHERE id = ?"
        user = DatabaseManager.execute_query(query, (session['user_id'],), fetch='one')
        
        if not user or not user['is_admin']:
            flash('Bạn không có quyền truy cập!', 'error')
            return redirect(url_for('index'))
        
        return f(*args, **kwargs)
    return decorated_function

def login_required(f):
    """Decorator kiểm tra đăng nhập"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Vui lòng đăng nhập để tiếp tục!', 'warning')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def rate_limit(max_requests=10, window=60):
    """Simple rate limiting decorator"""
    request_counts = {}
    
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            client_ip = request.environ.get('REMOTE_ADDR')
            current_time = datetime.now()
            
            # Clean old entries
            cutoff_time = current_time.timestamp() - window
            request_counts[client_ip] = [
                req_time for req_time in request_counts.get(client_ip, [])
                if req_time > cutoff_time
            ]
            
            # Check rate limit
            if len(request_counts.get(client_ip, [])) >= max_requests:
                flash('Quá nhiều yêu cầu. Vui lòng thử lại sau.', 'error')
                return redirect(request.referrer or url_for('index'))
            
            # Add current request
            if client_ip not in request_counts:
                request_counts[client_ip] = []
            request_counts[client_ip].append(current_time.timestamp())
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def sanitize_html(text):
    """Làm sạch HTML input để tránh XSS"""
    if not text:
        return text
    
    # Remove potential dangerous tags
    dangerous_tags = ['<script', '<iframe', '<object', '<embed', '<form']
    
    for tag in dangerous_tags:
        text = text.replace(tag.lower(), '').replace(tag.upper(), '')
    
    return text

def log_activity(user_id, action, details=None):
    """Log user activity"""
    query = """
        INSERT INTO activity_logs (user_id, action, details, created_at) 
        VALUES (?, ?, ?, ?)
    """
    
    try:
        DatabaseManager.execute_query(
            query, 
            (user_id, action, details, datetime.now())
        )
    except:
        # Logging shouldn't break the app
        pass

def get_cart_count(user_id):
    """Lấy số lượng items trong giỏ hàng"""
    query = "SELECT COALESCE(SUM(quantity), 0) as total FROM cart WHERE user_id = ?"
    result = DatabaseManager.execute_query(query, (user_id,), fetch='one')
    return result['total'] if result else 0

def cleanup_old_sessions():
    """Cleanup old session data (có thể chạy định kỳ)"""
    # Implementation depends on how you store sessions
    pass

def backup_database(db_path='shop.db'):
    """Backup database"""
    import shutil
    backup_path = f"{db_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(db_path, backup_path)
    return backup_path

# Template filters cho Jinja2
def register_template_filters(app):
    """Đăng ký các filter tùy chỉnh cho templates"""
    
    @app.template_filter('currency')
    def currency_filter(amount):
        return format_currency(amount)
    
    @app.template_filter('datetime')
    def datetime_filter(dt):
        return format_datetime(dt)
    
    @app.template_filter('product_status')
    def product_status_filter(stock):
        return get_product_status(stock)
    
    @app.template_filter('truncate_words')
    def truncate_words_filter(text, length=50):
        if not text:
            return ''
        if len(text) <= length:
            return text
        return text[:length] + '...'