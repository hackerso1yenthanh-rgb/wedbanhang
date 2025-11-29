import sqlite3

conn = sqlite3.connect('shop.db')
c = conn.cursor()

# Create popup_notification table
c.execute('''
CREATE TABLE IF NOT EXISTS popup_notification (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    subtitle TEXT,
    image_path TEXT,
    button_text TEXT DEFAULT 'Đóng',
    enabled BOOLEAN DEFAULT 1,
    width INTEGER DEFAULT 500,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

# Check if table is empty before inserting
c.execute('SELECT COUNT(*) FROM popup_notification')
if c.fetchone()[0] == 0:
    # Insert default Black Friday popup
    c.execute('''
    INSERT INTO popup_notification (title, subtitle, image_path, button_text, enabled, width)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', ('Black Friday', 'Giảm sâu đến 99% - Giá chỉ từ 9000đ', '', 'SĂN NGAY', 1, 600))

conn.commit()
conn.close()
print('Popup notification table created successfully in shop.db!')
