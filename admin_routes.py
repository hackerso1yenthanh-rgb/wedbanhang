"""
Admin Routes - Quản lý các route dành cho admin
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.utils import secure_filename
import sqlite3
import os
from datetime import datetime
from functools import wraps
from product_scraper import ProductScraper
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
from product_templates import get_template_for_category, generate_description

# Tạo Blueprint cho admin
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    """Decorator kiểm tra quyền admin"""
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

def allowed_file(filename):
    """Kiểm tra file có được phép upload không"""
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ============ DASHBOARD ============

@admin_bp.route('/')
@admin_required
def dashboard():
    """Trang dashboard admin - Thống kê tổng quan"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Thống kê tổng quan
    cursor.execute("SELECT COUNT(*) FROM users WHERE is_admin = 0")
    total_users = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM products")
    total_products = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM orders")
    total_orders = cursor.fetchone()[0]
    
    cursor.execute("SELECT COALESCE(SUM(total), 0) FROM orders WHERE status != 'cancelled'")
    total_revenue = cursor.fetchone()[0]
    
    # Đơn hàng gần đây
    cursor.execute('''
        SELECT o.*, u.username 
        FROM orders o 
        JOIN users u ON o.user_id = u.id 
        ORDER BY o.created_at DESC 
        LIMIT 10
    ''')
    recent_orders = cursor.fetchall()
    
    # Sản phẩm bán chạy
    cursor.execute('''
        SELECT p.name, SUM(oi.quantity) as sold
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        GROUP BY p.id, p.name
        ORDER BY sold DESC
        LIMIT 5
    ''')
    bestsellers = cursor.fetchall()
    
    conn.close()
    
    stats = {
        'total_users': total_users,
        'total_products': total_products, 
        'total_orders': total_orders,
        'total_revenue': total_revenue
    }
    
    return render_template('admin/dashboard.html', stats=stats, 
                         recent_orders=recent_orders, bestsellers=bestsellers)

# ============ QUẢN LÝ SẢN PHẨM ============

@admin_bp.route('/products')
@admin_required
def products():
    """Danh sách sản phẩm với tìm kiếm và lọc"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Lấy tham số tìm kiếm
    search = request.args.get('search', '').strip()
    category_filter = request.args.get('category', '')
    stock_filter = request.args.get('stock', '')
    sort_by = request.args.get('sort', 'newest')  # newest, name, price, stock
    
    # Build query động
    query = '''
        SELECT p.*, c.name as category_name 
        FROM products p 
        LEFT JOIN categories c ON p.category_id = c.id 
        WHERE 1=1
    '''
    params = []
    
    # Thêm điều kiện tìm kiếm
    if search:
        query += ' AND (p.name LIKE ? OR p.description LIKE ?)'
        search_param = f'%{search}%'
        params.extend([search_param, search_param])
    
    # Lọc theo danh mục
    if category_filter:
        query += ' AND p.category_id = ?'
        params.append(category_filter)
    
    # Lọc theo tình trạng kho
    if stock_filter == 'in_stock':
        query += ' AND p.stock > 5'
    elif stock_filter == 'low_stock':
        query += ' AND p.stock > 0 AND p.stock <= 5'
    elif stock_filter == 'out_of_stock':
        query += ' AND p.stock = 0'
    
    # Sắp xếp
    if sort_by == 'name':
        query += ' ORDER BY p.name ASC'
    elif sort_by == 'price_asc':
        query += ' ORDER BY p.price ASC'
    elif sort_by == 'price_desc':
        query += ' ORDER BY p.price DESC'
    elif sort_by == 'stock':
        query += ' ORDER BY p.stock DESC'
    else:  # newest
        query += ' ORDER BY p.created_at DESC'
    
    cursor.execute(query, params)
    products_list = cursor.fetchall()
    
    cursor.execute("SELECT * FROM categories")
    categories = cursor.fetchall()
    
    conn.close()
    
    return render_template('admin/products.html', 
                         products=products_list, 
                         categories=categories,
                         search=search,
                         category_filter=category_filter,
                         stock_filter=stock_filter,
                         sort_by=sort_by)

@admin_bp.route('/products/add', methods=['GET', 'POST'])
@admin_required
def product_add():
    """Thêm sản phẩm mới"""
    if request.method == 'POST':
        name = request.form['name']
        description = request.form.get('description', '')
        price = float(request.form['price'])
        category_id = int(request.form['category_id'])
        stock = int(request.form.get('stock', 0))
        
        # Handle multiple file uploads
        image_filename = 'placeholder.jpg'
        uploaded_files = request.files.getlist('images')
        
        if uploaded_files and uploaded_files[0].filename:
            # Lưu ảnh đầu tiên làm ảnh chính
            first_file = uploaded_files[0]
            if allowed_file(first_file.filename):
                filename = secure_filename(first_file.filename)
                image_filename = f"product_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                first_file.save(os.path.join('static/images', image_filename))
        
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO products (name, description, price, image, category_id, stock) 
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, description, price, image_filename, category_id, stock))
        
        product_id = cursor.lastrowid
        
        # Lưu tất cả ảnh vào thư mục images với tên chứa product_id
        for idx, file in enumerate(uploaded_files):
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                saved_filename = f"product_{product_id}_{idx}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
                file.save(os.path.join('static/images', saved_filename))
                
                # Cập nhật ảnh chính nếu là ảnh đầu tiên
                if idx == 0:
                    cursor.execute("UPDATE products SET image = ? WHERE id = ?", (saved_filename, product_id))
        
        conn.commit()
        conn.close()
        
        flash(f'Thêm sản phẩm thành công với {len(uploaded_files)} ảnh!', 'success')
        return redirect(url_for('admin.products'))
    
    # GET request
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM categories")
    categories = cursor.fetchall()
    conn.close()
    
    return render_template('admin/product_form.html', categories=categories)

@admin_bp.route('/products/<int:product_id>/edit', methods=['GET', 'POST'])
@admin_required
def product_edit(product_id):
    """Sửa sản phẩm"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form.get('description', '')
        price = float(request.form['price'])
        category_id = int(request.form['category_id'])
        stock = int(request.form.get('stock', 0))
        
        # Get current product
        cursor.execute("SELECT image FROM products WHERE id = ?", (product_id,))
        current_product = cursor.fetchone()
        if not current_product:
            flash('Sản phẩm không tồn tại!', 'error')
            return redirect(url_for('admin.products'))
        
        image_filename = current_product[0]
        
        # Handle new file upload
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                # Delete old image
                if image_filename != 'placeholder.jpg':
                    old_path = os.path.join('static/images', image_filename)
                    if os.path.exists(old_path):
                        os.remove(old_path)
                
                filename = secure_filename(file.filename)
                image_filename = f"product_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                file.save(os.path.join('static/images', image_filename))
        
        cursor.execute('''
            UPDATE products 
            SET name=?, description=?, price=?, image=?, category_id=?, stock=?
            WHERE id=?
        ''', (name, description, price, image_filename, category_id, stock, product_id))
        
        conn.commit()
        conn.close()
        
        flash('Cập nhật sản phẩm thành công!', 'success')
        return redirect(url_for('admin.products'))
    
    # GET request
    cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    product = cursor.fetchone()
    
    if not product:
        flash('Sản phẩm không tồn tại!', 'error')
        return redirect(url_for('admin.products'))
    
    cursor.execute("SELECT * FROM categories")
    categories = cursor.fetchall()
    
    conn.close()
    
    return render_template('admin/product_form.html', product=product, categories=categories)

@admin_bp.route('/products/import', methods=['GET', 'POST'])
@admin_required
def product_import():
    """Import sản phẩm từ URL"""
    if request.method == 'POST':
        url = request.form.get('url', '').strip()
        category_id = request.form.get('category_id')
        
        if not url:
            flash('Vui lòng nhập URL sản phẩm!', 'error')
            return redirect(url_for('admin.product_import'))
        
        if not category_id:
            flash('Vui lòng chọn danh mục!', 'error')
            return redirect(url_for('admin.product_import'))
        
        try:
            # Scrape sản phẩm
            scraper = ProductScraper()
            product_data = scraper.scrape_product(url)
            
            if 'error' in product_data:
                flash(f'Lỗi: {product_data["error"]}', 'error')
                return redirect(url_for('admin.product_import'))
            
            # Download hình ảnh đầu tiên
            image_filename = 'placeholder.jpg'
            if product_data.get('images'):
                downloaded = scraper.download_image(product_data['images'][0])
                if downloaded:
                    image_filename = downloaded
            
            # Lưu vào database
            conn = sqlite3.connect('shop.db')
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO products (name, description, price, image, category_id, stock) 
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                product_data['name'],
                product_data['description'],
                product_data['price'],
                image_filename,
                int(category_id),
                0  # Mặc định hết hàng, admin cập nhật sau
            ))
            
            conn.commit()
            conn.close()
            
            flash(f'✅ Import thành công sản phẩm: {product_data["name"]}', 'success')
            return redirect(url_for('admin.products'))
            
        except Exception as e:
            flash(f'Lỗi: {str(e)}', 'error')
            return redirect(url_for('admin.product_import'))
    
    # GET request
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM categories")
    categories = cursor.fetchall()
    conn.close()
    
    return render_template('admin/product_import.html', categories=categories)

@admin_bp.route('/products/scrape-preview', methods=['POST'])
@admin_required
def product_scrape_preview():
    """Preview sản phẩm trước khi import (AJAX)"""
    url = request.json.get('url', '').strip()
    
    if not url:
        return jsonify({'error': 'URL không hợp lệ'}), 400
    
    try:
        scraper = ProductScraper()
        product_data = scraper.scrape_product(url)
        return jsonify(product_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/products/<int:product_id>/delete', methods=['POST'])
@admin_required
def product_delete(product_id):
    """Xóa sản phẩm"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT image FROM products WHERE id = ?", (product_id,))
    product = cursor.fetchone()
    
    if product:
        # Delete image file
        if product[0] != 'placeholder.jpg':
            image_path = os.path.join('static/images', product[0])
            if os.path.exists(image_path):
                os.remove(image_path)
        
        cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
        conn.commit()
        flash('Xóa sản phẩm thành công!', 'success')
    else:
        flash('Sản phẩm không tồn tại!', 'error')
    
    conn.close()
    return redirect(url_for('admin.products'))

# ============ QUẢN LÝ SẢN PHẨM MUA KÈM ============

@admin_bp.route('/products/<int:product_id>/bundles')
@admin_required
def product_bundles(product_id):
    """Quản lý sản phẩm mua kèm cho một sản phẩm"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Lấy thông tin sản phẩm chính
    cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    product = cursor.fetchone()
    
    if not product:
        flash('Sản phẩm không tồn tại!', 'error')
        return redirect(url_for('admin.products'))
    
    # Lấy danh sách sản phẩm mua kèm hiện tại
    cursor.execute('''
        SELECT pb.*, p.name, p.price, p.image, p.stock
        FROM product_bundles pb
        JOIN products p ON pb.bundle_product_id = p.id
        WHERE pb.product_id = ?
        ORDER BY pb.display_order, pb.created_at
    ''', (product_id,))
    bundles = cursor.fetchall()
    
    # Lấy tất cả sản phẩm để thêm vào bundle (trừ sản phẩm hiện tại)
    cursor.execute('''
        SELECT p.*, c.name as category_name
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.id != ?
        ORDER BY p.name
    ''', (product_id,))
    available_products = cursor.fetchall()
    
    conn.close()
    
    return render_template('admin/product_bundles.html', 
                         product=product, 
                         bundles=bundles,
                         available_products=available_products)

@admin_bp.route('/products/<int:product_id>/bundles/add', methods=['POST'])
@admin_required
def product_bundle_add(product_id):
    """Thêm sản phẩm mua kèm"""
    bundle_product_id = request.form.get('bundle_product_id', type=int)
    bundle_price = request.form.get('bundle_price', type=float)
    bundle_discount = request.form.get('bundle_discount', type=int, default=0)
    display_order = request.form.get('display_order', type=int, default=0)
    
    if not bundle_product_id:
        flash('Vui lòng chọn sản phẩm!', 'error')
        return redirect(url_for('admin.product_bundles', product_id=product_id))
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Kiểm tra sản phẩm đã tồn tại trong bundle chưa
    cursor.execute('''
        SELECT id FROM product_bundles 
        WHERE product_id = ? AND bundle_product_id = ?
    ''', (product_id, bundle_product_id))
    
    if cursor.fetchone():
        flash('Sản phẩm này đã có trong danh sách mua kèm!', 'warning')
        conn.close()
        return redirect(url_for('admin.product_bundles', product_id=product_id))
    
    # Thêm bundle mới
    cursor.execute('''
        INSERT INTO product_bundles 
        (product_id, bundle_product_id, bundle_price, bundle_discount, display_order)
        VALUES (?, ?, ?, ?, ?)
    ''', (product_id, bundle_product_id, bundle_price, bundle_discount, display_order))
    
    conn.commit()
    conn.close()
    
    flash('Thêm sản phẩm mua kèm thành công!', 'success')
    return redirect(url_for('admin.product_bundles', product_id=product_id))

@admin_bp.route('/bundles/<int:bundle_id>/edit', methods=['POST'])
@admin_required
def product_bundle_edit(bundle_id):
    """Sửa thông tin sản phẩm mua kèm"""
    bundle_price = request.form.get('bundle_price', type=float)
    bundle_discount = request.form.get('bundle_discount', type=int, default=0)
    display_order = request.form.get('display_order', type=int, default=0)
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE product_bundles 
        SET bundle_price = ?, bundle_discount = ?, display_order = ?
        WHERE id = ?
    ''', (bundle_price, bundle_discount, display_order, bundle_id))
    
    # Lấy product_id để redirect
    cursor.execute("SELECT product_id FROM product_bundles WHERE id = ?", (bundle_id,))
    result = cursor.fetchone()
    product_id = result[0] if result else None
    
    conn.commit()
    conn.close()
    
    flash('Cập nhật sản phẩm mua kèm thành công!', 'success')
    return redirect(url_for('admin.product_bundles', product_id=product_id))

@admin_bp.route('/bundles/<int:bundle_id>/delete', methods=['POST'])
@admin_required
def product_bundle_delete(bundle_id):
    """Xóa sản phẩm mua kèm"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Lấy product_id trước khi xóa
    cursor.execute("SELECT product_id FROM product_bundles WHERE id = ?", (bundle_id,))
    result = cursor.fetchone()
    product_id = result[0] if result else None
    
    cursor.execute("DELETE FROM product_bundles WHERE id = ?", (bundle_id,))
    conn.commit()
    conn.close()
    
    flash('Xóa sản phẩm mua kèm thành công!', 'success')
    return redirect(url_for('admin.product_bundles', product_id=product_id))

# ============ QUẢN LÝ ĐƠN HÀNG ============

@admin_bp.route('/orders')
@admin_required
def orders():
    """Danh sách đơn hàng"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    status_filter = request.args.get('status', '')
    
    query = '''
        SELECT o.*, u.username, u.email
        FROM orders o
        JOIN users u ON o.user_id = u.id
    '''
    params = []
    
    if status_filter:
        query += " WHERE o.status = ?"
        params.append(status_filter)
    
    query += " ORDER BY o.created_at DESC"
    
    cursor.execute(query, params)
    orders_list = cursor.fetchall()
    
    conn.close()
    
    return render_template('admin/orders.html', orders=orders_list, status_filter=status_filter)

@admin_bp.route('/orders/<int:order_id>')
@admin_required
def order_detail(order_id):
    """Chi tiết đơn hàng"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT o.*, u.username, u.email
        FROM orders o
        JOIN users u ON o.user_id = u.id
        WHERE o.id = ?
    ''', (order_id,))
    order = cursor.fetchone()
    
    if not order:
        flash('Đơn hàng không tồn tại!', 'error')
        return redirect(url_for('admin.orders'))
    
    cursor.execute('''
        SELECT oi.*, p.name, p.image
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        WHERE oi.order_id = ?
    ''', (order_id,))
    order_items = cursor.fetchall()
    
    conn.close()
    
    return render_template('admin/order_detail.html', order=order, order_items=order_items)

@admin_bp.route('/orders/<int:order_id>/update-status', methods=['POST'])
@admin_required
def order_update_status(order_id):
    """Cập nhật trạng thái đơn hàng"""
    status = request.form.get('status')
    
    if status not in ['pending', 'processing', 'shipped', 'delivered', 'cancelled']:
        flash('Trạng thái không hợp lệ!', 'error')
        return redirect(url_for('admin.order_detail', order_id=order_id))
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
    conn.commit()
    conn.close()
    
    flash('Cập nhật trạng thái thành công!', 'success')
    return redirect(url_for('admin.order_detail', order_id=order_id))

# ============ QUẢN LÝ BANNER ============

@admin_bp.route('/banners')
@admin_required
def banners():
    """Quản lý banners"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM banners ORDER BY display_order, created_at DESC")
    banners_list = cursor.fetchall()
    
    conn.close()
    return render_template('admin/banners.html', banners=banners_list)

@admin_bp.route('/banners/add', methods=['GET', 'POST'])
@admin_required
def banner_add():
    """Thêm banner mới"""
    if request.method == 'POST':
        title = request.form['title']
        subtitle = request.form.get('subtitle', '')
        link_url = request.form.get('link_url', '')
        button_text = request.form.get('button_text', 'Xem ngay')
        banner_type = request.form.get('banner_type', 'main')
        position = request.form.get('position', 'carousel')
        background_color = request.form.get('background_color', '#007bff')
        text_color = request.form.get('text_color', '#ffffff')
        display_order = request.form.get('display_order', 0, type=int)
        is_active = 1 if 'is_active' in request.form else 0
        
        # Handle file upload
        image_filename = 'banner_default.jpg'
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                if allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    image_filename = f"banner_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                    try:
                        # Ensure images directory exists
                        os.makedirs('static/images', exist_ok=True)
                        file.save(os.path.join('static/images', image_filename))
                    except Exception as e:
                        flash(f'Lỗi khi upload ảnh: {str(e)}', 'error')
                        return redirect(url_for('admin.banner_add'))
                else:
                    flash('Chỉ chấp nhận file ảnh: PNG, JPG, JPEG, GIF, WEBP', 'error')
                    return redirect(url_for('admin.banner_add'))
        
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO banners (title, subtitle, image, link_url, button_text, 
                               banner_type, position, background_color, text_color, 
                               display_order, is_active) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (title, subtitle, image_filename, link_url, button_text, 
              banner_type, position, background_color, text_color, display_order, is_active))
        
        conn.commit()
        conn.close()
        
        flash('Thêm banner thành công!', 'success')
        return redirect(url_for('admin.banners'))
    
    return render_template('admin/banner_form.html')

@admin_bp.route('/banners/<int:banner_id>/edit', methods=['GET', 'POST'])
@admin_required
def banner_edit(banner_id):
    """Sửa banner"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    if request.method == 'POST':
        title = request.form['title']
        subtitle = request.form.get('subtitle', '')
        link_url = request.form.get('link_url', '')
        button_text = request.form.get('button_text', 'Xem ngay')
        banner_type = request.form.get('banner_type', 'main')
        position = request.form.get('position', 'carousel')
        background_color = request.form.get('background_color', '#007bff')
        text_color = request.form.get('text_color', '#ffffff')
        display_order = request.form.get('display_order', 0, type=int)
        is_active = 1 if 'is_active' in request.form else 0
        
        # Get current banner
        cursor.execute("SELECT image FROM banners WHERE id = ?", (banner_id,))
        current_banner = cursor.fetchone()
        if not current_banner:
            flash('Banner không tồn tại!', 'error')
            return redirect(url_for('admin.banners'))
        
        image_filename = current_banner[0]
        
        # Handle new file upload
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                if allowed_file(file.filename):
                    # Delete old image
                    if image_filename and image_filename != 'banner_default.jpg':
                        old_path = os.path.join('static/images', image_filename)
                        if os.path.exists(old_path):
                            try:
                                os.remove(old_path)
                            except OSError:
                                pass
                    
                    filename = secure_filename(file.filename)
                    image_filename = f"banner_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                    try:
                        os.makedirs('static/images', exist_ok=True)
                        file.save(os.path.join('static/images', image_filename))
                    except Exception as e:
                        flash(f'Lỗi khi upload ảnh: {str(e)}', 'error')
                        conn.close()
                        return redirect(url_for('admin.banner_edit', banner_id=banner_id))
                else:
                    flash('Chỉ chấp nhận file ảnh: PNG, JPG, JPEG, GIF, WEBP', 'error')
                    conn.close()
                    return redirect(url_for('admin.banner_edit', banner_id=banner_id))
        
        cursor.execute('''
            UPDATE banners SET title=?, subtitle=?, image=?, link_url=?, button_text=?,
                             banner_type=?, position=?, background_color=?, text_color=?, 
                             display_order=?, is_active=?
            WHERE id=?
        ''', (title, subtitle, image_filename, link_url, button_text,
              banner_type, position, background_color, text_color, display_order, 
              is_active, banner_id))
        
        conn.commit()
        conn.close()
        
        flash('Cập nhật banner thành công!', 'success')
        return redirect(url_for('admin.banners'))
    
    cursor.execute("SELECT * FROM banners WHERE id = ?", (banner_id,))
    banner = cursor.fetchone()
    
    if not banner:
        flash('Banner không tồn tại!', 'error')
        return redirect(url_for('admin.banners'))
    
    conn.close()
    return render_template('admin/banner_form.html', banner=banner)

@admin_bp.route('/banners/<int:banner_id>/delete', methods=['POST'])
@admin_required
def banner_delete(banner_id):
    """Xóa banner"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT image FROM banners WHERE id = ?", (banner_id,))
    banner = cursor.fetchone()
    
    if banner:
        # Delete image file
        if banner[0] != 'banner_default.jpg':
            image_path = os.path.join('static/images', banner[0])
            if os.path.exists(image_path):
                os.remove(image_path)
        
        cursor.execute("DELETE FROM banners WHERE id = ?", (banner_id,))
        conn.commit()
        flash('Xóa banner thành công!', 'success')
    else:
        flash('Banner không tồn tại!', 'error')
    
    conn.close()
    return redirect(url_for('admin.banners'))

# ============ QUẢN LÝ DANH MỤC ============

@admin_bp.route('/categories')
@admin_required
def categories():
    """Quản lý danh mục với tìm kiếm"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Lấy tham số tìm kiếm
    search = request.args.get('search', '').strip()
    
    # Build query
    if search:
        cursor.execute('''
            SELECT c.*, COUNT(p.id) as product_count 
            FROM categories c 
            LEFT JOIN products p ON c.id = p.category_id 
            WHERE c.name LIKE ? OR c.description LIKE ?
            GROUP BY c.id
            ORDER BY c.name
        ''', (f'%{search}%', f'%{search}%'))
    else:
        cursor.execute('''
            SELECT c.*, COUNT(p.id) as product_count 
            FROM categories c 
            LEFT JOIN products p ON c.id = p.category_id 
            GROUP BY c.id
            ORDER BY c.name
        ''')
    
    categories_list = cursor.fetchall()
    
    conn.close()
    return render_template('admin/categories.html', 
                         categories=categories_list, 
                         search=search)

@admin_bp.route('/categories/add', methods=['POST'])
@admin_required
def category_add():
    """Thêm danh mục mới"""
    name = request.form['name']
    description = request.form.get('description', '')
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute("INSERT INTO categories (name, description) VALUES (?, ?)", 
                      (name, description))
        conn.commit()
        flash('Thêm danh mục thành công!', 'success')
    except sqlite3.IntegrityError:
        flash('Danh mục đã tồn tại!', 'error')
    
    conn.close()
    return redirect(url_for('admin.categories'))

@admin_bp.route('/categories/<int:category_id>/edit', methods=['POST'])
@admin_required
def category_edit(category_id):
    """Sửa danh mục"""
    name = request.form['name']
    description = request.form.get('description', '')
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("UPDATE categories SET name=?, description=? WHERE id=?",
                  (name, description, category_id))
    conn.commit()
    conn.close()
    
    flash('Cập nhật danh mục thành công!', 'success')
    return redirect(url_for('admin.categories'))

@admin_bp.route('/categories/<int:category_id>/delete', methods=['POST'])
@admin_required
def category_delete(category_id):
    """Xóa danh mục"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Kiểm tra xem có sản phẩm nào sử dụng danh mục này không
    cursor.execute("SELECT COUNT(*) FROM products WHERE category_id = ?", (category_id,))
    count = cursor.fetchone()[0]
    
    if count > 0:
        flash(f'Không thể xóa! Có {count} sản phẩm đang sử dụng danh mục này.', 'error')
    else:
        cursor.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        conn.commit()
        flash('Xóa danh mục thành công!', 'success')
    
    conn.close()
    return redirect(url_for('admin.categories'))

# ============ QUẢN LÝ BỘ LỌC DANH MỤC ============

@admin_bp.route('/category-filters')
@admin_required
def category_filters():
    """Quản lý bộ lọc cho từng danh mục"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Lấy danh sách categories
    cursor.execute("SELECT id, name FROM categories ORDER BY name")
    categories_list = cursor.fetchall()
    
    # Lấy filters (có thể lọc theo category)
    category_filter = request.args.get('category', '')
    if category_filter:
        cursor.execute("""
            SELECT cf.*, c.name as category_name 
            FROM category_filters cf
            JOIN categories c ON cf.category_id = c.id
            WHERE cf.category_id = ?
            ORDER BY cf.category_id, cf.filter_type, cf.display_order
        """, (category_filter,))
    else:
        cursor.execute("""
            SELECT cf.*, c.name as category_name 
            FROM category_filters cf
            JOIN categories c ON cf.category_id = c.id
            ORDER BY cf.category_id, cf.filter_type, cf.display_order
        """)
    
    filters_list = cursor.fetchall()
    
    conn.close()
    return render_template('admin/category_filters.html', 
                          filters=filters_list, 
                          categories=categories_list)

@admin_bp.route('/category-filters/add', methods=['POST'])
@admin_required
def add_category_filter():
    """Thêm bộ lọc mới"""
    category_id = request.form['category_id']
    filter_type = request.form['filter_type']
    filter_name = request.form['filter_name']
    filter_value = request.form['filter_value']
    display_order = request.form.get('display_order', 0)
    is_active = 1 if 'is_active' in request.form else 0
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO category_filters 
            (category_id, filter_type, filter_name, filter_value, display_order, is_active)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (category_id, filter_type, filter_name, filter_value, display_order, is_active))
        conn.commit()
        flash('Thêm bộ lọc thành công!', 'success')
    except Exception as e:
        flash(f'Lỗi: {str(e)}', 'danger')
    
    conn.close()
    return redirect(url_for('admin.category_filters'))

@admin_bp.route('/category-filters/<int:filter_id>/edit', methods=['POST'])
@admin_required
def edit_category_filter(filter_id):
    """Sửa bộ lọc"""
    category_id = request.form['category_id']
    filter_type = request.form['filter_type']
    filter_name = request.form['filter_name']
    filter_value = request.form['filter_value']
    display_order = request.form.get('display_order', 0)
    is_active = 1 if 'is_active' in request.form else 0
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("""
        UPDATE category_filters 
        SET category_id=?, filter_type=?, filter_name=?, filter_value=?, 
            display_order=?, is_active=?
        WHERE id=?
    """, (category_id, filter_type, filter_name, filter_value, display_order, is_active, filter_id))
    
    conn.commit()
    conn.close()
    
    flash('Cập nhật bộ lọc thành công!', 'success')
    return redirect(url_for('admin.category_filters'))

@admin_bp.route('/category-filters/<int:filter_id>/delete', methods=['POST'])
@admin_required
def delete_category_filter(filter_id):
    """Xóa bộ lọc"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM category_filters WHERE id = ?", (filter_id,))
    conn.commit()
    conn.close()
    
    flash('Xóa bộ lọc thành công!', 'success')
    return redirect(url_for('admin.category_filters'))

# ============ QUẢN LÝ NGƯỜI DÙNG ============

@admin_bp.route('/users')
@admin_required
def users():
    """Quản lý người dùng"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM users ORDER BY created_at DESC")
    users_list = cursor.fetchall()
    
    conn.close()
    return render_template('admin/users.html', users=users_list)

@admin_bp.route('/users/<int:user_id>/toggle-admin', methods=['POST'])
@admin_required
def user_toggle_admin(user_id):
    """Bật/tắt quyền admin"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT is_admin FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    
    if user:
        new_status = 0 if user[0] else 1
        cursor.execute("UPDATE users SET is_admin = ? WHERE id = ?", (new_status, user_id))
        conn.commit()
        flash('Cập nhật quyền thành công!', 'success')
    else:
        flash('Người dùng không tồn tại!', 'error')
    
    conn.close()
    return redirect(url_for('admin.users'))

# ============ CÀI ĐẶT ============

@admin_bp.route('/settings')
@admin_required
def settings():
    """Cài đặt hệ thống"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM admin_settings ORDER BY setting_key")
    settings_list = cursor.fetchall()
    
    conn.close()
    return render_template('admin/settings.html', settings=settings_list)

@admin_bp.route('/settings/update', methods=['POST'])
@admin_required
def settings_update():
    """Cập nhật cài đặt"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    for key, value in request.form.items():
        if key.startswith('setting_'):
            setting_key = key.replace('setting_', '')
            cursor.execute('''
                UPDATE admin_settings 
                SET setting_value = ?, updated_at = CURRENT_TIMESTAMP 
                WHERE setting_key = ?
            ''', (value, setting_key))
    
    conn.commit()
    conn.close()
    
    flash('Cập nhật cài đặt thành công!', 'success')
    return redirect(url_for('admin.settings'))

# ============ QUẢN LÝ THANH TOÁN ============

@admin_bp.route('/payment-settings')
@admin_required
def payment_settings():
    """Quản lý phương thức thanh toán"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM payment_settings ORDER BY id")
    payment_methods = cursor.fetchall()
    
    conn.close()
    return render_template('admin/payment_settings.html', payment_methods=payment_methods)

@admin_bp.route('/payment-methods/add', methods=['POST'])
@admin_required
def add_payment_method():
    """Thêm phương thức thanh toán mới"""
    payment_method = request.form.get('payment_method')
    bank_name = request.form.get('bank_name')
    account_number = request.form.get('account_number')
    account_name = request.form.get('account_name')
    notes = request.form.get('notes')
    is_enabled = 1 if request.form.get('is_enabled') else 0
    
    # Xử lý upload QR code
    qr_code_url = None
    if 'qr_code_file' in request.files:
        qr_file = request.files['qr_code_file']
        if qr_file and qr_file.filename:
            filename = secure_filename(qr_file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"qr_{timestamp}_{filename}"
            qr_path = os.path.join('static/images', filename)
            qr_file.save(qr_path)
            qr_code_url = filename
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO payment_settings 
        (payment_method, is_enabled, bank_name, account_number, account_name, qr_code_url, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (payment_method, is_enabled, bank_name, account_number, account_name, qr_code_url, notes))
    
    conn.commit()
    conn.close()
    
    flash('Đã thêm phương thức thanh toán mới!', 'success')
    return redirect(url_for('admin.payment_settings'))

@admin_bp.route('/payment-methods/<int:payment_id>/edit', methods=['POST'])
@admin_required
def edit_payment_method(payment_id):
    """Chỉnh sửa phương thức thanh toán"""
    payment_method = request.form.get('payment_method')
    bank_name = request.form.get('bank_name')
    account_number = request.form.get('account_number')
    account_name = request.form.get('account_name')
    notes = request.form.get('notes')
    is_enabled = 1 if request.form.get('is_enabled') else 0
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Lấy QR code cũ
    cursor.execute("SELECT qr_code_url FROM payment_settings WHERE id = ?", (payment_id,))
    old_qr = cursor.fetchone()
    qr_code_url = old_qr[0] if old_qr else None
    
    # Xử lý upload QR code mới
    if 'qr_code_file' in request.files:
        qr_file = request.files['qr_code_file']
        if qr_file and qr_file.filename:
            filename = secure_filename(qr_file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"qr_{timestamp}_{filename}"
            qr_path = os.path.join('static/images', filename)
            qr_file.save(qr_path)
            qr_code_url = filename
    
    cursor.execute('''
        UPDATE payment_settings 
        SET payment_method = ?, is_enabled = ?, bank_name = ?, 
            account_number = ?, account_name = ?, qr_code_url = ?, notes = ?
        WHERE id = ?
    ''', (payment_method, is_enabled, bank_name, account_number, account_name, qr_code_url, notes, payment_id))
    
    conn.commit()
    conn.close()
    
    flash('Đã cập nhật phương thức thanh toán!', 'success')
    return redirect(url_for('admin.payment_settings'))

@admin_bp.route('/payment-methods/<int:payment_id>/toggle', methods=['POST'])
@admin_required
def toggle_payment_method(payment_id):
    """Bật/tắt phương thức thanh toán"""
    data = request.get_json()
    is_enabled = 1 if data.get('is_enabled') else 0
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("UPDATE payment_settings SET is_enabled = ? WHERE id = ?", (is_enabled, payment_id))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@admin_bp.route('/payment-methods/<int:payment_id>/delete', methods=['POST'])
@admin_required
def delete_payment_method(payment_id):
    """Xóa phương thức thanh toán"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM payment_settings WHERE id = ?", (payment_id,))
    conn.commit()
    conn.close()
    
    flash('Đã xóa phương thức thanh toán!', 'success')
    return redirect(url_for('admin.payment_settings'))

# ============ API LẤY TEMPLATE ============

@admin_bp.route('/api/product-template/<int:category_id>')
@admin_required
def get_product_template(category_id):
    """API trả về template thông số kỹ thuật theo danh mục"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Lấy tên danh mục
    cursor.execute("SELECT name FROM categories WHERE id = ?", (category_id,))
    category = cursor.fetchone()
    conn.close()
    
    if not category:
        return jsonify({"error": "Danh mục không tồn tại"}), 404
    
    category_name = category[0]
    template_info = get_template_for_category(category_name)
    
    return jsonify({
        "category_name": category_name,
        "specs_fields": template_info.get("specs_fields", []),
        "has_template": len(template_info.get("specs_fields", [])) > 0
    })

# ============ QUẢN LÝ ĐÁNH GIÁ ============

@admin_bp.route('/reviews')
@admin_required
def reviews():
    """Danh sách đánh giá"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Lấy danh sách reviews với thông tin sản phẩm
    cursor.execute('''
        SELECT r.id, r.product_id, p.name as product_name, r.user_name, 
               r.rating, r.comment, r.status, r.created_at
        FROM reviews r
        LEFT JOIN products p ON r.product_id = p.id
        ORDER BY r.created_at DESC
    ''')
    reviews_list = cursor.fetchall()
    
    # Thống kê
    cursor.execute("SELECT COUNT(*) FROM reviews WHERE status = 'pending'")
    pending_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM reviews WHERE status = 'approved'")
    approved_count = cursor.fetchone()[0]
    
    conn.close()
    
    return render_template('admin/reviews.html', 
                         reviews=reviews_list,
                         pending_count=pending_count,
                         approved_count=approved_count)

@admin_bp.route('/reviews/<int:review_id>/approve', methods=['POST'])
@admin_required
def review_approve(review_id):
    """Duyệt đánh giá"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("UPDATE reviews SET status = 'approved' WHERE id = ?", (review_id,))
    conn.commit()
    conn.close()
    
    flash('Đã duyệt đánh giá!', 'success')
    return redirect(url_for('admin.reviews'))

@admin_bp.route('/reviews/<int:review_id>/reject', methods=['POST'])
@admin_required
def review_reject(review_id):
    """Từ chối đánh giá"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("UPDATE reviews SET status = 'rejected' WHERE id = ?", (review_id,))
    conn.commit()
    conn.close()
    
    flash('Đã từ chối đánh giá!', 'warning')
    return redirect(url_for('admin.reviews'))

@admin_bp.route('/reviews/<int:review_id>/delete', methods=['POST'])
@admin_required
def review_delete(review_id):
    """Xóa đánh giá"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM reviews WHERE id = ?", (review_id,))
    conn.commit()
    conn.close()
    
    flash('Đã xóa đánh giá!', 'success')
    return redirect(url_for('admin.reviews'))

# ============ QUẢN LÝ KHUYẾN MÃI ============

@admin_bp.route('/promotions')
@admin_required
def promotions():
    """Danh sách khuyến mãi"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM promotions ORDER BY display_order, id DESC")
    promotions_list = cursor.fetchall()
    
    conn.close()
    return render_template('admin/promotions.html', promotions=promotions_list)

@admin_bp.route('/promotions/add', methods=['GET', 'POST'])
@admin_required  
def promotion_add():
    """Thêm khuyến mãi"""
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        discount_percent = request.form.get('discount_percent', 0)
        conditions = request.form.get('conditions')
        is_active = 1 if request.form.get('is_active') else 0
        display_order = request.form.get('display_order', 0)
        
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO promotions (title, description, discount_percent, conditions, is_active, display_order)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (title, description, discount_percent, conditions, is_active, display_order))
        
        conn.commit()
        conn.close()
        
        flash('Đã thêm khuyến mãi!', 'success')
        return redirect(url_for('admin.promotions'))
    
    return render_template('admin/promotion_form.html')

@admin_bp.route('/promotions/<int:promotion_id>/edit', methods=['GET', 'POST'])
@admin_required
def promotion_edit(promotion_id):
    """Sửa khuyến mãi"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        discount_percent = request.form.get('discount_percent', 0)
        conditions = request.form.get('conditions')
        is_active = 1 if request.form.get('is_active') else 0
        display_order = request.form.get('display_order', 0)
        
        cursor.execute('''
            UPDATE promotions 
            SET title = ?, description = ?, discount_percent = ?, conditions = ?, 
                is_active = ?, display_order = ?
            WHERE id = ?
        ''', (title, description, discount_percent, conditions, is_active, display_order, promotion_id))
        
        conn.commit()
        conn.close()
        
        flash('Đã cập nhật khuyến mãi!', 'success')
        return redirect(url_for('admin.promotions'))
    
    cursor.execute("SELECT * FROM promotions WHERE id = ?", (promotion_id,))
    promotion = cursor.fetchone()
    conn.close()
    
    return render_template('admin/promotion_form.html', promotion=promotion)

@admin_bp.route('/promotions/<int:promotion_id>/delete', methods=['POST'])
@admin_required
def promotion_delete(promotion_id):
    """Xóa khuyến mãi"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM promotions WHERE id = ?", (promotion_id,))
    conn.commit()
    conn.close()
    
    flash('Đã xóa khuyến mãi!', 'success')
    return redirect(url_for('admin.promotions'))

# ============ QUẢN LÝ SHOWROOM ============

@admin_bp.route('/showrooms')
@admin_required
def showrooms():
    """Danh sách showroom"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM showrooms ORDER BY display_order, id")
    showrooms_list = cursor.fetchall()
    
    conn.close()
    return render_template('admin/showrooms.html', showrooms=showrooms_list)

@admin_bp.route('/showrooms/add', methods=['GET', 'POST'])
@admin_required
def showroom_add():
    """Thêm showroom"""
    if request.method == 'POST':
        name = request.form.get('name')
        address = request.form.get('address')
        city = request.form.get('city')
        phone = request.form.get('phone')
        is_new = 1 if request.form.get('is_new') else 0
        display_order = request.form.get('display_order', 0)
        
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO showrooms (name, address, city, phone, is_new, display_order)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, address, city, phone, is_new, display_order))
        
        conn.commit()
        conn.close()
        
        flash('Đã thêm showroom!', 'success')
        return redirect(url_for('admin.showrooms'))
    
    return render_template('admin/showroom_form.html')

@admin_bp.route('/showrooms/<int:showroom_id>/edit', methods=['GET', 'POST'])
@admin_required
def showroom_edit(showroom_id):
    """Sửa showroom"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    if request.method == 'POST':
        name = request.form.get('name')
        address = request.form.get('address')
        city = request.form.get('city')
        phone = request.form.get('phone')
        is_new = 1 if request.form.get('is_new') else 0
        display_order = request.form.get('display_order', 0)
        
        cursor.execute('''
            UPDATE showrooms 
            SET name = ?, address = ?, city = ?, phone = ?, is_new = ?, display_order = ?
            WHERE id = ?
        ''', (name, address, city, phone, is_new, display_order, showroom_id))
        
        conn.commit()
        conn.close()
        
        flash('Đã cập nhật showroom!', 'success')
        return redirect(url_for('admin.showrooms'))
    
    cursor.execute("SELECT * FROM showrooms WHERE id = ?", (showroom_id,))
    showroom = cursor.fetchone()
    conn.close()
    
    return render_template('admin/showroom_form.html', showroom=showroom)

@admin_bp.route('/showrooms/<int:showroom_id>/delete', methods=['POST'])
@admin_required
def showroom_delete(showroom_id):
    """Xóa showroom"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM showrooms WHERE id = ?", (showroom_id,))
    conn.commit()
    conn.close()
    
    flash('Đã xóa showroom!', 'success')
    return redirect(url_for('admin.showrooms'))

# ============ QUẢN LÝ TRANG NỘI DUNG ============

@admin_bp.route('/pages')
@admin_required
def pages():
    """Danh sách các trang nội dung"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, slug, title, meta_description, is_active, display_order, created_at, updated_at
        FROM pages
        ORDER BY display_order ASC, id DESC
    ''')
    pages = cursor.fetchall()
    conn.close()
    
    return render_template('admin/pages.html', pages=pages)

@admin_bp.route('/pages/add', methods=['GET', 'POST'])
@admin_required
def pages_add():
    """Thêm trang mới"""
    if request.method == 'POST':
        slug = request.form.get('slug', '').strip().lower().replace(' ', '-')
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        meta_description = request.form.get('meta_description', '').strip()
        is_active = 1 if request.form.get('is_active') else 0
        display_order = request.form.get('display_order', 0, type=int)
        
        if not slug or not title:
            flash('Slug và tiêu đề không được để trống!', 'error')
            return redirect(url_for('admin.pages_add'))
        
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        
        # Kiểm tra slug đã tồn tại
        cursor.execute("SELECT id FROM pages WHERE slug = ?", (slug,))
        if cursor.fetchone():
            flash('Slug đã tồn tại!', 'error')
            conn.close()
            return redirect(url_for('admin.pages_add'))
        
        cursor.execute('''
            INSERT INTO pages (slug, title, content, meta_description, is_active, display_order)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (slug, title, content, meta_description, is_active, display_order))
        
        conn.commit()
        conn.close()
        
        flash('Đã thêm trang mới!', 'success')
        return redirect(url_for('admin.pages'))
    
    return render_template('admin/page_form.html', page=None)

@admin_bp.route('/pages/import', methods=['GET', 'POST'])
@admin_required
def pages_import():
    """Import trang từ URL - Tự động"""
    if request.method == 'POST':
        import_url = request.form.get('import_url', '').strip()
        
        if not import_url:
            flash('URL không được để trống!', 'error')
            return redirect(url_for('admin.pages_import'))
        
        try:
            import requests
            from bs4 import BeautifulSoup
            import re
            from urllib.parse import urlparse
            
            # Fetch webpage
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1'
            }
            
            response = requests.get(import_url, headers=headers, timeout=15, verify=False)
            response.encoding = response.apparent_encoding or 'utf-8'
            
            if response.status_code != 200:
                flash(f'Không thể truy cập URL! Status code: {response.status_code}', 'error')
                return redirect(url_for('admin.pages_import'))
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Auto-generate slug from URL
            parsed_url = urlparse(import_url)
            url_path = parsed_url.path.strip('/').split('/')[-1]
            slug = re.sub(r'[^a-z0-9-]', '-', url_path.lower())
            slug = re.sub(r'-+', '-', slug).strip('-')
            
            # If slug empty, generate from title
            if not slug:
                slug = 'page-' + str(hash(import_url))[:8]
            
            # Extract title
            title = soup.find('title')
            if title:
                title = title.get_text().strip()
                # Clean title
                title = re.sub(r'\s*[|\-–—]\s*.*$', '', title)  # Remove "| Site Name"
            else:
                title = slug.replace('-', ' ').title()
            
            # Extract meta description
            meta_desc = soup.find('meta', attrs={'name': 'description'}) or soup.find('meta', attrs={'property': 'og:description'})
            meta_description = meta_desc.get('content', '').strip() if meta_desc else ''
            
            # Extract main content with better selectors
            content = ''
            selectors = [
                # GearVN specific
                '.page-content',
                '.page-wrapper',
                '.page-main',
                # Common selectors
                'article',
                'main',
                '[role="main"]',
                '#main-content',
                '#content',
                '.content',
                '.post-content',
                '.entry-content',
                '.article-content',
                '.page-content',
                '.main-content',
                # Shopify
                '.rte',
                '.shopify-policy__container',
                # Generic
                '.container .row',
                'body'
            ]
            
            for selector in selectors:
                content_element = soup.select_one(selector)
                if content_element:
                    # Clone to avoid modifying original
                    content_element = content_element
                    
                    # Remove unwanted tags
                    for tag in content_element.select('script, style, noscript, iframe, nav, header, footer, aside, .sidebar, .nav, .menu, .header, .footer, #header, #footer, [class*="nav"], [class*="menu"], [class*="sidebar"], [id*="sidebar"]'):
                        tag.decompose()
                    
                    # Get HTML content
                    content = str(content_element)
                    
                    # Clean up
                    content = re.sub(r'<(div|section|span)[^>]*>\s*</\1>', '', content)  # Empty tags
                    content = re.sub(r'\s+', ' ', content)  # Multiple spaces
                    
                    if len(content.strip()) > 100:  # Has meaningful content
                        break
            
            if not content or len(content.strip()) < 100:
                flash('Không thể trích xuất nội dung từ trang! Vui lòng thử URL khác.', 'error')
                return render_template('admin/page_import.html', import_url=import_url)
            
            # Save to database
            conn = sqlite3.connect('shop.db')
            cursor = conn.cursor()
            
            # Check if slug exists, auto-increment
            original_slug = slug
            counter = 1
            while True:
                cursor.execute("SELECT id FROM pages WHERE slug = ?", (slug,))
                if not cursor.fetchone():
                    break
                slug = f"{original_slug}-{counter}"
                counter += 1
            
            cursor.execute('''
                INSERT INTO pages (slug, title, content, meta_description, is_active, display_order)
                VALUES (?, ?, ?, ?, 1, 0)
            ''', (slug, title, content, meta_description))
            
            conn.commit()
            page_id = cursor.lastrowid
            conn.close()
            
            flash(f'✓ Đã import trang "{title}" thành công! Slug: {slug}', 'success')
            return redirect(url_for('admin.pages_edit', page_id=page_id))
            
        except requests.exceptions.Timeout:
            flash('⏱ Timeout! URL phản hồi quá lâu. Vui lòng thử lại.', 'error')
        except requests.exceptions.ConnectionError:
            flash('🔌 Không thể kết nối đến URL! Kiểm tra kết nối Internet.', 'error')
        except requests.exceptions.RequestException as e:
            flash(f'❌ Lỗi khi tải trang: {str(e)}', 'error')
        except Exception as e:
            flash(f'❌ Lỗi: {str(e)}', 'error')
        
        return redirect(url_for('admin.pages_import'))
    
    return render_template('admin/page_import.html')

@admin_bp.route('/pages/import-bulk', methods=['GET', 'POST'])
@admin_required
def pages_import_bulk():
    """Import nhiều trang từ JSON"""
    if request.method == 'POST':
        json_data = request.form.get('json_data', '').strip()
        
        if not json_data:
            flash('Dữ liệu JSON không được để trống!', 'error')
            return redirect(url_for('admin.pages_import_bulk'))
        
        try:
            import json
            pages_list = json.loads(json_data)
            
            if not isinstance(pages_list, list):
                flash('Dữ liệu JSON phải là một mảng!', 'error')
                return redirect(url_for('admin.pages_import_bulk'))
            
            conn = sqlite3.connect('shop.db')
            cursor = conn.cursor()
            
            success_count = 0
            error_count = 0
            errors = []
            
            for idx, page_data in enumerate(pages_list):
                try:
                    slug = page_data.get('slug', '').strip().lower().replace(' ', '-')
                    title = page_data.get('title', '').strip()
                    content = page_data.get('content', '').strip()
                    meta_description = page_data.get('meta_description', '').strip()
                    is_active = page_data.get('is_active', 1)
                    display_order = page_data.get('display_order', 0)
                    
                    if not slug or not title:
                        errors.append(f'Dòng {idx+1}: Thiếu slug hoặc title')
                        error_count += 1
                        continue
                    
                    # Check if slug exists
                    cursor.execute("SELECT id FROM pages WHERE slug = ?", (slug,))
                    if cursor.fetchone():
                        errors.append(f'Dòng {idx+1}: Slug "{slug}" đã tồn tại')
                        error_count += 1
                        continue
                    
                    cursor.execute('''
                        INSERT INTO pages (slug, title, content, meta_description, is_active, display_order)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (slug, title, content, meta_description, is_active, display_order))
                    
                    success_count += 1
                    
                except Exception as e:
                    errors.append(f'Dòng {idx+1}: {str(e)}')
                    error_count += 1
            
            conn.commit()
            conn.close()
            
            if success_count > 0:
                flash(f'✓ Import thành công {success_count} trang!', 'success')
            
            if error_count > 0:
                flash(f'✗ Có {error_count} lỗi: {"; ".join(errors[:5])}', 'warning')
            
            return redirect(url_for('admin.pages'))
            
        except json.JSONDecodeError as e:
            flash(f'Lỗi JSON: {str(e)}', 'error')
        except Exception as e:
            flash(f'Lỗi: {str(e)}', 'error')
        
        return redirect(url_for('admin.pages_import_bulk'))
    
    return render_template('admin/page_import_bulk.html')

@admin_bp.route('/pages/export')
@admin_required
def pages_export():
    """Export tất cả trang ra JSON"""
    import json
    from flask import Response
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT slug, title, content, meta_description, is_active, display_order
        FROM pages
        ORDER BY display_order ASC, id ASC
    ''')
    rows = cursor.fetchall()
    conn.close()
    
    pages_list = []
    for row in rows:
        pages_list.append({
            'slug': row[0],
            'title': row[1],
            'content': row[2] if row[2] else '',
            'meta_description': row[3] if row[3] else '',
            'is_active': row[4],
            'display_order': row[5]
        })
    
    json_data = json.dumps(pages_list, ensure_ascii=False, indent=2)
    
    return Response(
        json_data,
        mimetype='application/json',
        headers={
            'Content-Disposition': 'attachment;filename=pages_export.json'
        }
    )

@admin_bp.route('/pages/<int:page_id>/edit', methods=['GET', 'POST'])
@admin_required
def pages_edit(page_id):
    """Chỉnh sửa trang"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    if request.method == 'POST':
        slug = request.form.get('slug', '').strip().lower().replace(' ', '-')
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        meta_description = request.form.get('meta_description', '').strip()
        is_active = 1 if request.form.get('is_active') else 0
        display_order = request.form.get('display_order', 0, type=int)
        
        if not slug or not title:
            flash('Slug và tiêu đề không được để trống!', 'error')
            conn.close()
            return redirect(url_for('admin.pages_edit', page_id=page_id))
        
        # Kiểm tra slug trùng với trang khác
        cursor.execute("SELECT id FROM pages WHERE slug = ? AND id != ?", (slug, page_id))
        if cursor.fetchone():
            flash('Slug đã tồn tại!', 'error')
            conn.close()
            return redirect(url_for('admin.pages_edit', page_id=page_id))
        
        cursor.execute('''
            UPDATE pages 
            SET slug = ?, title = ?, content = ?, meta_description = ?, 
                is_active = ?, display_order = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (slug, title, content, meta_description, is_active, display_order, page_id))
        
        conn.commit()
        conn.close()
        
        flash('Đã cập nhật trang!', 'success')
        return redirect(url_for('admin.pages'))
    
    cursor.execute('SELECT * FROM pages WHERE id = ?', (page_id,))
    page = cursor.fetchone()
    conn.close()
    
    if not page:
        flash('Không tìm thấy trang!', 'error')
        return redirect(url_for('admin.pages'))
    
    return render_template('admin/page_form.html', page=page)

@admin_bp.route('/pages/<int:page_id>/toggle', methods=['POST'])
@admin_required
def pages_toggle(page_id):
    """Bật/tắt trang"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT is_active FROM pages WHERE id = ?", (page_id,))
    current = cursor.fetchone()
    
    if current:
        new_status = 0 if current[0] else 1
        cursor.execute("UPDATE pages SET is_active = ? WHERE id = ?", (new_status, page_id))
        conn.commit()
        flash('Đã cập nhật trạng thái!', 'success')
    
    conn.close()
    return redirect(url_for('admin.pages'))

@admin_bp.route('/pages/<int:page_id>/delete', methods=['POST'])
@admin_required
def pages_delete(page_id):
    """Xóa trang"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM pages WHERE id = ?", (page_id,))
    conn.commit()
    conn.close()
    
    flash('Đã xóa trang!', 'success')
    return redirect(url_for('admin.pages'))

# ============ QUẢN LÝ SECTION TRANG CHỦ ============

@admin_bp.route('/section-settings')
@admin_required
def section_settings():
    """Quản lý các section trên trang chủ"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, section_key, section_title, section_color, filter_tags, display_order, is_active, created_at, category_ids 
        FROM section_settings 
        ORDER BY display_order ASC
    ''')
    sections = cursor.fetchall()
    
    cursor.execute('SELECT id, name FROM categories ORDER BY name')
    categories = cursor.fetchall()
    
    conn.close()
    
    return render_template('admin/section_settings.html', sections=sections, categories=categories)

@admin_bp.route('/section-settings/add', methods=['GET', 'POST'])
@admin_required
def section_settings_add():
    """Thêm section mới"""
    if request.method == 'GET':
        # Redirect về trang section-settings nếu truy cập trực tiếp
        flash('Vui lòng sử dụng nút "Thêm Section Mới" để thêm section!', 'info')
        return redirect(url_for('admin.section_settings'))
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    section_key = request.form.get('section_key', '').strip().lower()
    section_title = request.form.get('section_title', '').strip()
    section_color = request.form.get('section_color', '#0984e3').strip()
    filter_tags = request.form.get('filter_tags', '').strip()
    display_order = request.form.get('display_order', 999, type=int)
    category_ids = ','.join(request.form.getlist('category_ids'))
    
    # Validate
    if not section_key or not section_title:
        flash('Section key và tiêu đề không được để trống!', 'error')
        return redirect(url_for('admin.section_settings'))
    
    # Kiểm tra trùng key
    cursor.execute('SELECT id FROM section_settings WHERE section_key = ?', (section_key,))
    if cursor.fetchone():
        flash('Section key đã tồn tại! Vui lòng chọn key khác.', 'error')
        conn.close()
        return redirect(url_for('admin.section_settings'))
    
    cursor.execute('''
        INSERT INTO section_settings (section_key, section_title, section_color, filter_tags, display_order, is_active, category_ids)
        VALUES (?, ?, ?, ?, ?, 1, ?)
    ''', (section_key, section_title, section_color, filter_tags, display_order, category_ids))
    
    conn.commit()
    conn.close()
    
    flash(f'Đã thêm section "{section_title}" thành công!', 'success')
    return redirect(url_for('admin.section_settings'))

@admin_bp.route('/section-settings/<int:section_id>/edit', methods=['GET', 'POST'])
@admin_required
def section_settings_edit(section_id):
    """Chỉnh sửa section"""
    if request.method == 'GET':
        flash('Vui lòng sử dụng nút "Edit" trên trang Section Settings!', 'info')
        return redirect(url_for('admin.section_settings'))
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    section_title = request.form.get('section_title', '').strip()
    section_color = request.form.get('section_color', '#0984e3').strip()
    filter_tags = request.form.get('filter_tags', '').strip()
    category_ids = ','.join(request.form.getlist('category_ids'))
    
    if not section_title:
        flash('Tiêu đề section không được để trống!', 'error')
        return redirect(url_for('admin.section_settings'))
    
    cursor.execute('''
        UPDATE section_settings 
        SET section_title = ?, section_color = ?, filter_tags = ?, category_ids = ?
        WHERE id = ?
    ''', (section_title, section_color, filter_tags, category_ids, section_id))
    
    conn.commit()
    conn.close()
    
    flash('Đã cập nhật section thành công!', 'success')
    return redirect(url_for('admin.section_settings'))

@admin_bp.route('/section-settings/<int:section_id>/toggle', methods=['POST'])
@admin_required
def section_settings_toggle(section_id):
    """Bật/tắt hiển thị section"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT is_active FROM section_settings WHERE id = ?', (section_id,))
    current = cursor.fetchone()
    
    if current:
        new_status = 0 if current[0] else 1
        cursor.execute('UPDATE section_settings SET is_active = ? WHERE id = ?', (new_status, section_id))
        conn.commit()
        flash(f'Đã {"bật" if new_status else "tắt"} hiển thị section!', 'success')
    
    conn.close()
    return redirect(url_for('admin.section_settings'))

@admin_bp.route('/section-settings/<int:section_id>/delete', methods=['POST'])
@admin_required
def section_settings_delete(section_id):
    """Xóa section"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM section_settings WHERE id = ?', (section_id,))
    conn.commit()
    conn.close()
    
    flash('Đã xóa section!', 'success')
    return redirect(url_for('admin.section_settings'))

# ============ QUẢN LÝ HEADER ============

@admin_bp.route('/header-settings', methods=['GET', 'POST'])
@admin_required
def header_settings():
    """Cấu hình header"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    if request.method == 'POST':
        logo_text = request.form.get('logo_text')
        hotline = request.form.get('hotline')
        promo_banner_text = request.form.get('promo_banner_text')
        header_color = request.form.get('header_color')
        show_promo_banner = 1 if request.form.get('show_promo_banner') else 0
        
        # Xử lý upload logo
        logo_url = None
        if 'logo_file' in request.files:
            logo_file = request.files['logo_file']
            if logo_file and logo_file.filename:
                if allowed_file(logo_file.filename):
                    filename = secure_filename(logo_file.filename)
                    # Thêm timestamp để tránh trùng tên
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    filename = f"logo_{timestamp}_{filename}"
                    logo_path = os.path.join('static/images', filename)
                    
                    # Tạo thư mục nếu chưa có
                    os.makedirs('static/images', exist_ok=True)
                    
                    logo_file.save(logo_path)
                    logo_url = filename
                    flash('Đã upload logo thành công!', 'success')
                else:
                    flash('Chỉ chấp nhận file ảnh: PNG, JPG, JPEG, GIF, WEBP', 'error')
        
        # Xử lý upload favicon
        if 'favicon_file' in request.files:
            favicon_file = request.files['favicon_file']
            if favicon_file and favicon_file.filename:
                if allowed_file(favicon_file.filename) or favicon_file.filename.endswith('.ico'):
                    # Tạo thư mục nếu chưa có
                    os.makedirs('static/images', exist_ok=True)
                    
                    # Lưu favicon.ico
                    favicon_path = os.path.join('static/images', 'favicon.ico')
                    favicon_file.save(favicon_path)
                    
                    # Tạo các kích thước khác nhau (32x32, 16x16) nếu có PIL
                    try:
                        from PIL import Image
                        img = Image.open(favicon_path)
                        
                        # Tạo favicon 32x32
                        img_32 = img.resize((32, 32), Image.Resampling.LANCZOS)
                        img_32.save(os.path.join('static/images', 'favicon-32x32.png'))
                        
                        # Tạo favicon 16x16
                        img_16 = img.resize((16, 16), Image.Resampling.LANCZOS)
                        img_16.save(os.path.join('static/images', 'favicon-16x16.png'))
                        
                        flash('Đã upload favicon thành công!', 'success')
                    except ImportError:
                        flash('Đã upload favicon (cài Pillow để tự động tạo các kích thước)', 'info')
                    except Exception as e:
                        flash(f'Đã upload favicon nhưng có lỗi: {str(e)}', 'warning')
                else:
                    flash('Favicon chỉ chấp nhận file .ico, .png', 'error')
        
        # Kiểm tra xem đã có settings chưa
        cursor.execute("SELECT id, logo_url FROM header_settings LIMIT 1")
        existing = cursor.fetchone()
        
        if existing:
            # Giữ logo cũ nếu không upload logo mới
            if not logo_url and existing[1]:
                logo_url = existing[1]
            
            cursor.execute('''
                UPDATE header_settings 
                SET logo_text = ?, hotline = ?, promo_banner_text = ?, 
                    header_color = ?, show_promo_banner = ?, logo_url = ?
                WHERE id = ?
            ''', (logo_text, hotline, promo_banner_text, header_color, show_promo_banner, logo_url, existing[0]))
        else:
            cursor.execute('''
                INSERT INTO header_settings (logo_text, hotline, promo_banner_text, header_color, show_promo_banner, logo_url)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (logo_text, hotline, promo_banner_text, header_color, show_promo_banner, logo_url))
        
        conn.commit()
        flash('Đã cập nhật cấu hình header!', 'success')
    
    cursor.execute("SELECT * FROM header_settings LIMIT 1")
    settings = cursor.fetchone()
    
    # Lấy menu items
    cursor.execute("SELECT * FROM menu_items ORDER BY menu_type, display_order")
    menu_items = cursor.fetchall()
    
    conn.close()
    
    return render_template('admin/header_settings.html', settings=settings, menu_items=menu_items)

@admin_bp.route('/menu-items/add', methods=['POST'])
@admin_required
def menu_item_add():
    """Thêm menu item"""
    title = request.form.get('title')
    link = request.form.get('link')
    icon = request.form.get('icon')
    menu_type = request.form.get('menu_type')
    display_order = request.form.get('display_order', 0)
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO menu_items (title, link, icon, menu_type, display_order)
        VALUES (?, ?, ?, ?, ?)
    ''', (title, link, icon, menu_type, display_order))
    
    conn.commit()
    conn.close()
    
    flash('Đã thêm menu item!', 'success')
    return redirect(url_for('admin.header_settings'))

@admin_bp.route('/menu-items/<int:menu_id>/delete', methods=['POST'])
@admin_required
def menu_item_delete(menu_id):
    """Xóa menu item"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM menu_items WHERE id = ?", (menu_id,))
    conn.commit()
    conn.close()
    
    flash('Đã xóa menu item!', 'success')
    return redirect(url_for('admin.header_settings'))

@admin_bp.route('/vertical-banners', methods=['GET', 'POST'])
@admin_required
def vertical_banners():
    """Quản lý banner dọc 2 bên"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    if request.method == 'POST':
        position = request.form.get('position')  # left-vertical or right-vertical
        title = request.form.get('title')
        subtitle = request.form.get('subtitle', '')
        link_url = request.form.get('link_url', '#')
        button_text = request.form.get('button_text', 'Xem ngay')
        is_active = 1 if request.form.get('is_active') else 0
        
        # Handle file upload
        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                if allowed_file(file.filename):
                    # Delete old image
                    cursor.execute("SELECT image FROM banners WHERE position = ? LIMIT 1", (position,))
                    old_banner = cursor.fetchone()
                    if old_banner and old_banner[0] and old_banner[0].startswith('banner_'):
                        old_path = os.path.join('static/images', old_banner[0])
                        if os.path.exists(old_path):
                            try:
                                os.remove(old_path)
                            except OSError:
                                pass
                    
                    filename = secure_filename(file.filename)
                    image_filename = f"banner_vertical_{position}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                    try:
                        os.makedirs('static/images', exist_ok=True)
                        file.save(os.path.join('static/images', image_filename))
                    except Exception as e:
                        flash(f'Lỗi khi upload ảnh: {str(e)}', 'error')
                        conn.close()
                        return redirect(url_for('admin.vertical_banners'))
                else:
                    flash('Chỉ chấp nhận file ảnh: PNG, JPG, JPEG, GIF, WEBP', 'error')
                    conn.close()
                    return redirect(url_for('admin.vertical_banners'))
        
        # Check if banner exists
        cursor.execute("SELECT id FROM banners WHERE position = ?", (position,))
        existing = cursor.fetchone()
        
        if existing:
            if image_filename:
                cursor.execute('''
                    UPDATE banners 
                    SET title=?, subtitle=?, image=?, link_url=?, button_text=?, is_active=?
                    WHERE position=?
                ''', (title, subtitle, image_filename, link_url, button_text, is_active, position))
            else:
                cursor.execute('''
                    UPDATE banners 
                    SET title=?, subtitle=?, link_url=?, button_text=?, is_active=?
                    WHERE position=?
                ''', (title, subtitle, link_url, button_text, is_active, position))
        else:
            if not image_filename:
                image_filename = f'banner_{position}.jpg'
            cursor.execute('''
                INSERT INTO banners (title, subtitle, image, link_url, button_text, 
                                   banner_type, position, is_active, display_order)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (title, subtitle, image_filename, link_url, button_text, 'side', position, is_active, 1))
        
        conn.commit()
        flash(f'Đã cập nhật banner {"trái" if position == "left-vertical" else "phải"}!', 'success')
        conn.close()
        return redirect(url_for('admin.vertical_banners'))
    
    # GET request
    cursor.execute("SELECT * FROM banners WHERE position = 'left-vertical' LIMIT 1")
    left_banner = cursor.fetchone()
    
    cursor.execute("SELECT * FROM banners WHERE position = 'right-vertical' LIMIT 1")
    right_banner = cursor.fetchone()
    
    conn.close()
    return render_template('admin/vertical_banners.html', 
                         left_banner=left_banner, 
                         right_banner=right_banner)

@admin_bp.route('/promo-banners', methods=['GET', 'POST'])
@admin_required
def promo_banners():
    """Quản lý banner quảng cáo sau sản phẩm đã xem"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    if request.method == 'POST':
        position = request.form.get('position')  # after-viewed-left or after-viewed-right
        title = request.form.get('title')
        subtitle = request.form.get('subtitle', '')
        link_url = request.form.get('link_url', '#')
        button_text = request.form.get('button_text', 'XEM NGAY')
        is_active = 1 if request.form.get('is_active') else 0
        
        # Handle file upload
        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                if allowed_file(file.filename):
                    cursor.execute("SELECT image FROM banners WHERE position = ? LIMIT 1", (position,))
                    old_banner = cursor.fetchone()
                    if old_banner and old_banner[0] and old_banner[0].startswith('banner_'):
                        old_path = os.path.join('static/images', old_banner[0])
                        if os.path.exists(old_path):
                            try:
                                os.remove(old_path)
                            except OSError:
                                pass
                    
                    filename = secure_filename(file.filename)
                    image_filename = f"banner_promo_{position}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                    try:
                        os.makedirs('static/images', exist_ok=True)
                        file.save(os.path.join('static/images', image_filename))
                    except Exception as e:
                        flash(f'Lỗi khi upload ảnh: {str(e)}', 'error')
                        conn.close()
                        return redirect(url_for('admin.promo_banners'))
                else:
                    flash('Chỉ chấp nhận file ảnh: PNG, JPG, JPEG, GIF, WEBP', 'error')
                    conn.close()
                    return redirect(url_for('admin.promo_banners'))
        
        # Check if banner exists
        cursor.execute("SELECT id FROM banners WHERE position = ?", (position,))
        existing = cursor.fetchone()
        
        if existing:
            if image_filename:
                cursor.execute('''
                    UPDATE banners 
                    SET title=?, subtitle=?, image=?, link_url=?, button_text=?, is_active=?
                    WHERE position=?
                ''', (title, subtitle, image_filename, link_url, button_text, is_active, position))
            else:
                cursor.execute('''
                    UPDATE banners 
                    SET title=?, subtitle=?, link_url=?, button_text=?, is_active=?
                    WHERE position=?
                ''', (title, subtitle, link_url, button_text, is_active, position))
        else:
            if not image_filename:
                image_filename = f'banner_{position}.jpg'
            cursor.execute('''
                INSERT INTO banners (title, subtitle, image, link_url, button_text, 
                                   banner_type, position, is_active, display_order)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (title, subtitle, image_filename, link_url, button_text, 'promo', position, is_active, 1))
        
        conn.commit()
        flash(f'Đã cập nhật banner {"trái" if position == "after-viewed-left" else "phải"}!', 'success')
        conn.close()
        return redirect(url_for('admin.promo_banners'))
    
    # GET request
    cursor.execute("SELECT * FROM banners WHERE position = 'after-viewed-left' LIMIT 1")
    left_banner = cursor.fetchone()
    
    cursor.execute("SELECT * FROM banners WHERE position = 'after-viewed-right' LIMIT 1")
    right_banner = cursor.fetchone()
    
    conn.close()
    return render_template('admin/promo_banners.html', 
                         left_banner=left_banner, 
                         right_banner=right_banner)

@admin_bp.route('/top-banner', methods=['GET', 'POST'])
@admin_required
def top_banner():
    """Quản lý top banner"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    if request.method == 'POST':
        image_url = request.form.get('image_url')
        link_url = request.form.get('link_url', '#')
        is_active = 1 if request.form.get('is_active') else 0
        
        # Xử lý upload file
        if 'banner_image' in request.files:
            file = request.files['banner_image']
            if file and file.filename:
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"banner_{timestamp}_{filename}"
                filepath = os.path.join('static/images', filename)
                file.save(filepath)
                image_url = f'/static/images/{filename}'
        
        # Kiểm tra xem đã có banner chưa
        cursor.execute("SELECT id FROM top_banner LIMIT 1")
        existing = cursor.fetchone()
        
        if existing:
            cursor.execute('''
                UPDATE top_banner 
                SET image_url = ?, link_url = ?, is_active = ?
                WHERE id = ?
            ''', (image_url, link_url, is_active, existing[0]))
        else:
            cursor.execute('''
                INSERT INTO top_banner (image_url, link_url, is_active)
                VALUES (?, ?, ?)
            ''', (image_url, link_url, is_active))
        
        conn.commit()
        flash('Đã cập nhật top banner!', 'success')
        conn.close()
        return redirect(url_for('admin.top_banner'))
    
    # GET request - hiển thị form
    cursor.execute("SELECT * FROM top_banner LIMIT 1")
    banner = cursor.fetchone()
    conn.close()
    
    return render_template('admin/top_banner.html', banner=banner)

# ============ QUẢN LÝ CHAT HỖ TRỢ ============

@admin_bp.route('/chat')
@admin_required
def chat():
    """Trang quản lý chat hỗ trợ"""
    return render_template('admin/chat.html')

@admin_bp.route('/chat/customers')
@admin_required
def chat_customers():
    """API: Lấy danh sách khách hàng đã chat"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            user_id,
            username,
            MAX(created_at) as last_time,
            (SELECT message FROM chat_messages cm2 
             WHERE cm2.user_id = cm.user_id 
             ORDER BY created_at DESC LIMIT 1) as last_message,
            COUNT(CASE WHEN is_read = 0 AND is_admin = 0 THEN 1 END) as unread_count
        FROM chat_messages cm
        WHERE user_id IS NOT NULL
        GROUP BY user_id, username
        ORDER BY last_time DESC
    ''')
    
    customers = cursor.fetchall()
    conn.close()
    
    result = []
    for customer in customers:
        result.append({
            'user_id': customer[0],
            'username': customer[1] or f'Khách #{customer[0]}',
            'last_time': customer[2],
            'last_message': customer[3] or '',
            'unread_count': customer[4]
        })
    
    return jsonify(result)

@admin_bp.route('/chat/messages/<int:user_id>')
@admin_required
def chat_messages_by_user(user_id):
    """API: Lấy tin nhắn của 1 khách hàng"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, user_id, username, message, is_admin, created_at, is_read
        FROM chat_messages
        WHERE user_id = ?
        ORDER BY created_at ASC
    ''', (user_id,))
    
    messages = cursor.fetchall()
    
    # Đánh dấu đã đọc
    cursor.execute('''
        UPDATE chat_messages 
        SET is_read = 1 
        WHERE user_id = ? AND is_admin = 0 AND is_read = 0
    ''', (user_id,))
    
    conn.commit()
    conn.close()
    
    result = []
    for msg in messages:
        result.append({
            'id': msg[0],
            'user_id': msg[1],
            'username': msg[2] or f'Khách #{msg[1]}',
            'message': msg[3],
            'is_admin': msg[4],
            'created_at': msg[5],
            'is_read': msg[6]
        })
    
    return jsonify(result)

@admin_bp.route('/chat/clear', methods=['POST'])
@admin_required
def chat_clear():
    """Xóa tất cả tin nhắn chat"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM chat_messages')
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Đã xóa tất cả chat'})

# ============ QUẢN LÝ FOOTER ============

@admin_bp.route('/footer')
@admin_required
def footer_settings():
    """Trang quản lý footer"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM footer_settings 
        ORDER BY section, display_order
    ''')
    
    footer_items = cursor.fetchall()
    conn.close()
    
    # Nhóm theo section
    sections = {
        'company': [],
        'support': [],
        'about': [],
        'social': [],
        'payment': [],
        'business': []
    }
    
    for item in footer_items:
        section = item[1]
        if section in sections:
            sections[section].append(item)
    
    return render_template('admin/footer.html', sections=sections)

@admin_bp.route('/footer/add', methods=['POST'])
@admin_required
def add_footer_item():
    """Thêm item footer mới"""
    section = request.form.get('section')
    title = request.form.get('title')
    content = request.form.get('content', '')
    link = request.form.get('link', '')
    icon = request.form.get('icon', '')
    display_order = request.form.get('display_order', 0)
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO footer_settings (section, title, content, link, icon, display_order)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (section, title, content, link, icon, display_order))
    
    conn.commit()
    conn.close()
    
    flash('Đã thêm thành công!', 'success')
    return redirect(url_for('admin.footer_settings'))

@admin_bp.route('/footer/edit/<int:item_id>', methods=['POST'])
@admin_required
def edit_footer_item(item_id):
    """Chỉnh sửa item footer"""
    title = request.form.get('title')
    content = request.form.get('content', '')
    link = request.form.get('link', '')
    icon = request.form.get('icon', '')
    display_order = request.form.get('display_order', 0)
    is_enabled = 1 if request.form.get('is_enabled') == 'on' else 0
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE footer_settings 
        SET title = ?, content = ?, link = ?, icon = ?, display_order = ?, is_enabled = ?
        WHERE id = ?
    ''', (title, content, link, icon, display_order, is_enabled, item_id))
    
    conn.commit()
    conn.close()
    
    flash('Đã cập nhật thành công!', 'success')
    return redirect(url_for('admin.footer_settings'))

@admin_bp.route('/footer/delete/<int:item_id>', methods=['POST'])
@admin_required
def delete_footer_item(item_id):
    """Xóa item footer"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM footer_settings WHERE id = ?', (item_id,))
    
    conn.commit()
    conn.close()
    
    flash('Đã xóa thành công!', 'success')
    return redirect(url_for('admin.footer_settings'))

# Social Chat Routes
@admin_bp.route('/social-chat')
@admin_required
def social_chat():
    """Quản lý social chat"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, platform, link, icon, color, enabled, position
        FROM social_chat 
        ORDER BY position
    ''')
    social_chats = cursor.fetchall()
    
    conn.close()
    return render_template('admin/social_chat.html', social_chats=social_chats)

@admin_bp.route('/social-chat/add', methods=['POST'])
@admin_required
def social_chat_add():
    """Thêm nền tảng chat mới"""
    platform = request.form['platform']
    link = request.form['link']
    icon = request.form['icon']
    color = request.form['color']
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Get max position
    cursor.execute('SELECT MAX(position) FROM social_chat')
    max_pos = cursor.fetchone()[0] or 0
    
    cursor.execute('''
        INSERT INTO social_chat (platform, link, icon, color, enabled, position)
        VALUES (?, ?, ?, ?, 1, ?)
    ''', (platform, link, icon, color, max_pos + 1))
    
    conn.commit()
    conn.close()
    
    flash('Thêm nền tảng thành công!', 'success')
    return redirect(url_for('admin.social_chat'))

@admin_bp.route('/social-chat/edit/<int:chat_id>', methods=['POST'])
@admin_required
def social_chat_edit(chat_id):
    """Sửa nền tảng chat"""
    platform = request.form['platform']
    link = request.form['link']
    icon = request.form['icon']
    color = request.form['color']
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE social_chat 
        SET platform=?, link=?, icon=?, color=?
        WHERE id=?
    ''', (platform, link, icon, color, chat_id))
    
    conn.commit()
    conn.close()
    
    flash('Cập nhật thành công!', 'success')
    return redirect(url_for('admin.social_chat'))

@admin_bp.route('/social-chat/delete/<int:chat_id>', methods=['POST'])
@admin_required
def social_chat_delete(chat_id):
    """Xóa nền tảng chat"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM social_chat WHERE id=?', (chat_id,))
    
    conn.commit()
    conn.close()
    
    flash('Đã xóa nền tảng!', 'success')
    return redirect(url_for('admin.social_chat'))

@admin_bp.route('/social-chat/toggle/<int:chat_id>', methods=['POST'])
@admin_required
def social_chat_toggle(chat_id):
    """Bật/tắt hiển thị nền tảng chat"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT enabled FROM social_chat WHERE id=?', (chat_id,))
    current = cursor.fetchone()[0]
    
    cursor.execute('UPDATE social_chat SET enabled=? WHERE id=?', (1 - current, chat_id))
    
    conn.commit()
    conn.close()
    
    flash('Đã cập nhật trạng thái!', 'success')
    return redirect(url_for('admin.social_chat'))

@admin_bp.route('/social-chat/reorder', methods=['POST'])
@admin_required
def social_chat_reorder():
    """Sắp xếp lại vị trí"""
    data = request.get_json()
    order = data.get('order', [])
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    for item in order:
        cursor.execute('UPDATE social_chat SET position=? WHERE id=?', 
                      (item['position'], item['id']))
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@admin_bp.route('/social-chat/delete-all', methods=['POST'])
@admin_required
def social_chat_delete_all():
    """Xóa tất cả nền tảng chat"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM social_chat')
    
    conn.commit()
    conn.close()
    
    flash('Đã xóa tất cả nền tảng chat!', 'success')
    return redirect(url_for('admin.social_chat'))

# ============ POPUP NOTIFICATION ============

@admin_bp.route('/popup-notification')
@admin_required
def popup_notification():
    """Quản lý popup thông báo"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM popup_notification ORDER BY id DESC LIMIT 1')
    popup = cursor.fetchone()
    
    conn.close()
    
    return render_template('admin/popup_notification.html', popup=popup)

@admin_bp.route('/popup-notification/update', methods=['POST'])
@admin_required
def popup_notification_update():
    """Cập nhật popup thông báo"""
    title = request.form.get('title')
    subtitle = request.form.get('subtitle')
    button_text = request.form.get('button_text', 'Đóng')
    enabled = 1 if request.form.get('enabled') else 0
    width = request.form.get('width', 500)
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Get current popup
    cursor.execute('SELECT id, image_path FROM popup_notification ORDER BY id DESC LIMIT 1')
    popup = cursor.fetchone()
    
    image_path = popup[1] if popup else ''
    
    # Handle image upload
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename and allowed_file(file.filename):
            # Delete old image if exists
            if image_path and os.path.exists(os.path.join('static/images', image_path)):
                os.remove(os.path.join('static/images', image_path))
            
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'popup_{timestamp}_{filename}'
            file.save(os.path.join('static/images', filename))
            image_path = filename
    
    # Delete image if requested
    if request.form.get('delete_image') == '1':
        if image_path and os.path.exists(os.path.join('static/images', image_path)):
            os.remove(os.path.join('static/images', image_path))
        image_path = ''
    
    if popup:
        # Update existing
        cursor.execute('''
            UPDATE popup_notification 
            SET title = ?, subtitle = ?, image_path = ?, button_text = ?, enabled = ?, width = ?
            WHERE id = ?
        ''', (title, subtitle, image_path, button_text, enabled, width, popup[0]))
    else:
        # Insert new
        cursor.execute('''
            INSERT INTO popup_notification (title, subtitle, image_path, button_text, enabled, width)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (title, subtitle, image_path, button_text, enabled, width))
    
    conn.commit()
    conn.close()
    
    flash('Đã cập nhật popup thông báo!', 'success')
    return redirect(url_for('admin.popup_notification'))

@admin_bp.route('/homepage-categories')
@admin_required
def homepage_categories():
    """Quản lý danh mục trang chủ"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, name, icon, image_url, link_url, display_order, is_active, created_at
        FROM homepage_categories
        ORDER BY display_order, name
    ''')
    categories = cursor.fetchall()
    
    conn.close()
    return render_template('admin/homepage_categories.html', categories=categories)

@admin_bp.route('/homepage-category/add', methods=['POST'])
@admin_required
def homepage_category_add():
    """Thêm danh mục trang chủ"""
    name = request.form['name']
    icon = request.form['icon']
    link_url = request.form.get('link_url', '')
    display_order = int(request.form.get('display_order', 0))
    is_active = 1 if request.form.get('is_active') else 0
    
    # Xử lý upload hình ảnh
    image_url = ''
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'category_{timestamp}_{filename}'
            file.save(os.path.join('static/images', filename))
            image_url = filename
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO homepage_categories (name, icon, image_url, link_url, display_order, is_active)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (name, icon, image_url, link_url, display_order, is_active))
    
    conn.commit()
    conn.close()
    
    flash('Thêm danh mục thành công!', 'success')
    return redirect(url_for('admin.homepage_categories'))

@admin_bp.route('/homepage-category/<int:category_id>/edit', methods=['POST'])
@admin_required
def homepage_category_edit(category_id):
    """Sửa danh mục trang chủ"""
    name = request.form['name']
    icon = request.form['icon']
    link_url = request.form.get('link_url', '')
    display_order = int(request.form.get('display_order', 0))
    is_active = 1 if request.form.get('is_active') else 0
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Lấy image_url hiện tại
    cursor.execute('SELECT image_url FROM homepage_categories WHERE id = ?', (category_id,))
    current_image = cursor.fetchone()[0] or ''
    
    # Xử lý upload hình ảnh mới
    image_url = current_image
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename and allowed_file(file.filename):
            # Xóa ảnh cũ
            if current_image and os.path.exists(os.path.join('static/images', current_image)):
                os.remove(os.path.join('static/images', current_image))
            
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'category_{timestamp}_{filename}'
            file.save(os.path.join('static/images', filename))
            image_url = filename
    
    cursor.execute('''
        UPDATE homepage_categories 
        SET name = ?, icon = ?, image_url = ?, link_url = ?, display_order = ?, is_active = ?
        WHERE id = ?
    ''', (name, icon, image_url, link_url, display_order, is_active, category_id))
    
    conn.commit()
    conn.close()
    
    flash('Cập nhật danh mục thành công!', 'success')
    return redirect(url_for('admin.homepage_categories'))

@admin_bp.route('/homepage-category/<int:category_id>/delete', methods=['POST'])
@admin_required
def homepage_category_delete(category_id):
    """Xóa danh mục trang chủ"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Lấy image để xóa file
    cursor.execute('SELECT image_url FROM homepage_categories WHERE id = ?', (category_id,))
    result = cursor.fetchone()
    if result and result[0]:
        image_path = os.path.join('static/images', result[0])
        if os.path.exists(image_path):
            os.remove(image_path)
    
    cursor.execute('DELETE FROM homepage_categories WHERE id = ?', (category_id,))
    
    conn.commit()
    conn.close()
    
    flash('Xóa danh mục thành công!', 'success')
    return redirect(url_for('admin.homepage_categories'))

# ============ QUẢN LÝ INLINE BANNERS ============

@admin_bp.route('/inline-banners')
@admin_required
def inline_banners():
    """Danh sách banner quảng cáo giữa sections"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM inline_banners 
        ORDER BY position ASC, created_at DESC
    ''')
    banners = cursor.fetchall()
    
    conn.close()
    
    return render_template('admin/inline_banners.html', banners=banners)

@admin_bp.route('/inline-banners/add', methods=['GET', 'POST'])
@admin_required
def inline_banner_add():
    """Thêm banner mới"""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        subtitle = request.form.get('subtitle', '').strip()
        link = request.form.get('link', '').strip()
        background_color = request.form.get('background_color', '#0984e3').strip()
        position = request.form.get('position', 0, type=int)
        
        # Upload image
        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                image_filename = f"inline_banner_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                file.save(os.path.join('static/images', image_filename))
        
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO inline_banners (title, subtitle, link, image, background_color, position, is_active)
            VALUES (?, ?, ?, ?, ?, ?, 1)
        ''', (title, subtitle, link, image_filename, background_color, position))
        
        conn.commit()
        conn.close()
        
        flash('Thêm banner thành công!', 'success')
        return redirect(url_for('admin.inline_banners'))
    
    return render_template('admin/inline_banner_form.html')

@admin_bp.route('/inline-banners/<int:banner_id>/edit', methods=['GET', 'POST'])
@admin_required
def inline_banner_edit(banner_id):
    """Chỉnh sửa banner"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        subtitle = request.form.get('subtitle', '').strip()
        link = request.form.get('link', '').strip()
        background_color = request.form.get('background_color', '#0984e3').strip()
        position = request.form.get('position', 0, type=int)
        
        # Get current banner
        cursor.execute('SELECT image FROM inline_banners WHERE id = ?', (banner_id,))
        current_banner = cursor.fetchone()
        image_filename = current_banner[0] if current_banner else None
        
        # Upload new image
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                # Delete old image
                if image_filename:
                    old_path = os.path.join('static/images', image_filename)
                    if os.path.exists(old_path):
                        os.remove(old_path)
                
                filename = secure_filename(file.filename)
                image_filename = f"inline_banner_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                file.save(os.path.join('static/images', image_filename))
        
        cursor.execute('''
            UPDATE inline_banners 
            SET title = ?, subtitle = ?, link = ?, image = ?, background_color = ?, position = ?
            WHERE id = ?
        ''', (title, subtitle, link, image_filename, background_color, position, banner_id))
        
        conn.commit()
        conn.close()
        
        flash('Cập nhật banner thành công!', 'success')
        return redirect(url_for('admin.inline_banners'))
    
    # GET request
    cursor.execute('SELECT * FROM inline_banners WHERE id = ?', (banner_id,))
    banner = cursor.fetchone()
    conn.close()
    
    if not banner:
        flash('Banner không tồn tại!', 'error')
        return redirect(url_for('admin.inline_banners'))
    
    return render_template('admin/inline_banner_form.html', banner=banner)

@admin_bp.route('/inline-banners/<int:banner_id>/toggle', methods=['POST'])
@admin_required
def inline_banner_toggle(banner_id):
    """Bật/tắt banner"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT is_active FROM inline_banners WHERE id = ?', (banner_id,))
    result = cursor.fetchone()
    
    if result:
        new_status = 0 if result[0] else 1
        cursor.execute('UPDATE inline_banners SET is_active = ? WHERE id = ?', (new_status, banner_id))
        conn.commit()
        flash(f"Đã {'bật' if new_status else 'tắt'} banner!", 'success')
    
    conn.close()
    return redirect(url_for('admin.inline_banners'))

@admin_bp.route('/inline-banners/<int:banner_id>/delete', methods=['POST'])
@admin_required
def inline_banner_delete(banner_id):
    """Xóa banner"""
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT image FROM inline_banners WHERE id = ?', (banner_id,))
    result = cursor.fetchone()
    
    if result and result[0]:
        image_path = os.path.join('static/images', result[0])
        if os.path.exists(image_path):
            os.remove(image_path)
    
    cursor.execute('DELETE FROM inline_banners WHERE id = ?', (banner_id,))
    conn.commit()
    conn.close()
    
    flash('Xóa banner thành công!', 'success')
    return redirect(url_for('admin.inline_banners'))
