# models/chat.py
# Định nghĩa bảng chat_messages cho hệ thống chat hỗ trợ

import sqlite3
from datetime import datetime

def init_chat_table():
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            message TEXT NOT NULL,
            is_admin INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_read INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

# Gọi hàm này khi khởi động app
if __name__ == '__main__':
    init_chat_table()
