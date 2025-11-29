# Email Configuration for Flask-Mail
# Thêm vào config.py hoặc app.py

"""
# Gmail SMTP Configuration (for development)
MAIL_SERVER = 'smtp.gmail.com'
MAIL_PORT = 587
MAIL_USE_TLS = True
MAIL_USERNAME = 'your-email@gmail.com'  # Thay bằng email thật
MAIL_PASSWORD = 'your-app-password'      # Dùng App Password, không phải password thường
MAIL_DEFAULT_SENDER = 'TechShop <your-email@gmail.com>'

# SendGrid Configuration (recommended for production)
MAIL_SERVER = 'smtp.sendgrid.net'
MAIL_PORT = 587
MAIL_USE_TLS = True
MAIL_USERNAME = 'apikey'
MAIL_PASSWORD = 'your-sendgrid-api-key'
MAIL_DEFAULT_SENDER = 'TechShop <noreply@techshop.com>'
"""

from flask_mail import Mail, Message
from datetime import datetime

# Initialize Mail (add to app.py after app creation)
# mail = Mail(app)

def send_welcome_email(user_email, username):
    """Gửi email chào mừng khi đăng ký"""
    msg = Message(
        subject='Chào mừng đến với TechShop!',
        recipients=[user_email],
        html=f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0;">
                    <h1 style="color: white; margin: 0;">Chào mừng đến TechShop! 🎉</h1>
                </div>
                
                <div style="background: #f8f9fa; padding: 30px; border-radius: 0 0 10px 10px;">
                    <h2 style="color: #667eea;">Xin chào {username}!</h2>
                    
                    <p>Cảm ơn bạn đã đăng ký tài khoản tại <strong>TechShop</strong>.</p>
                    
                    <p>Bạn giờ đã có thể:</p>
                    <ul>
                        <li>✅ Mua sắm các sản phẩm laptop, PC gaming cao cấp</li>
                        <li>✅ Theo dõi đơn hàng của mình</li>
                        <li>✅ Lưu sản phẩm yêu thích</li>
                        <li>✅ Nhận thông báo về ưu đãi đặc biệt</li>
                    </ul>
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="http://localhost:5000/products" 
                           style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                                  color: white; 
                                  padding: 15px 40px; 
                                  text-decoration: none; 
                                  border-radius: 25px; 
                                  display: inline-block;
                                  font-weight: bold;">
                            Khám phá sản phẩm ngay!
                        </a>
                    </div>
                    
                    <p style="color: #666; font-size: 14px; margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd;">
                        Nếu bạn có bất kỳ câu hỏi nào, đừng ngần ngại liên hệ với chúng tôi.<br>
                        Email: support@techshop.com | Hotline: 1900.0000 <!-- Thay bằng hotline thật -->
                    </p>
                </div>
            </div>
        </body>
        </html>
        """
    )
    # mail.send(msg)
    return True

def send_order_confirmation(order_id, customer_email, customer_name, total, items, order_date=None):
    """Gửi email xác nhận đơn hàng"""
    if not order_date:
        order_date = datetime.now().strftime('%d/%m/%Y %H:%M')
    
    items_html = ""
    for item in items:
        items_html += f"""
        <tr>
            <td style="padding: 10px; border-bottom: 1px solid #eee;">{item['name']}</td>
            <td style="padding: 10px; border-bottom: 1px solid #eee; text-align: center;">{item['quantity']}</td>
            <td style="padding: 10px; border-bottom: 1px solid #eee; text-align: right;">{item['price']:,.0f}₫</td>
        </tr>
        """
    
    msg = Message(
        subject=f'Xác nhận đơn hàng #{order_id} - TechShop',
        recipients=[customer_email],
        html=f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <div style="background: linear-gradient(135deg, #56ab2f 0%, #a8e063 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0;">
                    <h1 style="color: white; margin: 0;">Đơn hàng đã được xác nhận! ✓</h1>
                </div>
                
                <div style="background: #f8f9fa; padding: 30px;">
                    <h2 style="color: #56ab2f;">Xin chào {customer_name}!</h2>
                    
                    <p>Cảm ơn bạn đã đặt hàng tại TechShop. Đơn hàng của bạn đã được xác nhận thành công.</p>
                    
                    <div style="background: white; padding: 20px; border-radius: 10px; margin: 20px 0;">
                        <h3 style="color: #333; margin-top: 0;">Thông tin đơn hàng</h3>
                        <p><strong>Mã đơn hàng:</strong> #{order_id}</p>
                        <p><strong>Ngày đặt:</strong> {order_date}</p>
                        <p><strong>Trạng thái:</strong> <span style="color: #56ab2f; font-weight: bold;">Đã xác nhận</span></p>
                    </div>
                    
                    <h3 style="color: #333;">Chi tiết sản phẩm</h3>
                    <table style="width: 100%; border-collapse: collapse; background: white; border-radius: 10px; overflow: hidden;">
                        <thead>
                            <tr style="background: #f0f0f0;">
                                <th style="padding: 10px; text-align: left;">Sản phẩm</th>
                                <th style="padding: 10px; text-align: center;">Số lượng</th>
                                <th style="padding: 10px; text-align: right;">Giá</th>
                            </tr>
                        </thead>
                        <tbody>
                            {items_html}
                            <tr>
                                <td colspan="2" style="padding: 15px; text-align: right; font-weight: bold; font-size: 18px;">Tổng cộng:</td>
                                <td style="padding: 15px; text-align: right; font-weight: bold; font-size: 18px; color: #dc3545;">{total:,.0f}₫</td>
                            </tr>
                        </tbody>
                    </table>
                    
                    <div style="background: #fff3cd; padding: 15px; border-radius: 10px; margin: 20px 0; border-left: 4px solid #ffc107;">
                        <p style="margin: 0; color: #856404;">
                            <strong>📦 Dự kiến giao hàng:</strong> 2-3 ngày làm việc<br>
                            Chúng tôi sẽ thông báo khi đơn hàng được giao cho đơn vị vận chuyển.
                        </p>
                    </div>
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="http://localhost:5000/orders" 
                           style="background: linear-gradient(135deg, #56ab2f 0%, #a8e063 100%); 
                                  color: white; 
                                  padding: 15px 40px; 
                                  text-decoration: none; 
                                  border-radius: 25px; 
                                  display: inline-block;
                                  font-weight: bold;">
                            Theo dõi đơn hàng
                        </a>
                    </div>
                </div>
                
                <div style="background: #e9ecef; padding: 20px; text-align: center; border-radius: 0 0 10px 10px;">
                    <p style="margin: 0; color: #666; font-size: 14px;">
                        Cảm ơn bạn đã tin tưởng TechShop!<br>
                        Mọi thắc mắc xin liên hệ: support@techshop.com | 1900.0000 <!-- Thay bằng hotline thật -->
                    </p>
                </div>
            </div>
        </body>
        </html>
        """
    )
    # mail.send(msg)
    return True

def send_shipping_notification(order_id, customer_email, tracking_number):
    """Gửi email thông báo đơn hàng đang giao"""
    msg = Message(
        subject=f'Đơn hàng #{order_id} đang được giao - TechShop',
        recipients=[customer_email],
        html=f"""
        <html>
        <body style="font-family: Arial, sans-serif;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #0984e3;">🚚 Đơn hàng đang trên đường giao đến bạn!</h2>
                <p>Đơn hàng #{order_id} của bạn đã được giao cho đơn vị vận chuyển.</p>
                <p><strong>Mã vận đơn:</strong> {tracking_number}</p>
                <p>Dự kiến giao hàng trong 1-2 ngày tới.</p>
            </div>
        </body>
        </html>
        """
    )
    # mail.send(msg)
    return True
