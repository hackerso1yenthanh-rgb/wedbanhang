import sqlite3

# Tạo bảng social_chat để quản lý các nút chat
conn = sqlite3.connect('shop.db')
cursor = conn.cursor()

# Tạo bảng social_chat
cursor.execute('''
    CREATE TABLE IF NOT EXISTS social_chat (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        platform TEXT NOT NULL,
        link TEXT NOT NULL,
        icon TEXT NOT NULL,
        color TEXT NOT NULL,
        enabled INTEGER DEFAULT 1,
        position INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')

# Thêm dữ liệu mẫu
social_platforms = [
    ('Messenger', 'https://m.me/yourpage', 'fab fa-facebook-messenger', '#0084FF', 1, 1),
    ('TikTok', 'https://www.tiktok.com/@yourshop', 'fab fa-tiktok', '#000000', 1, 2),
    ('YouTube', 'https://www.youtube.com/@yourshop', 'fab fa-youtube', '#FF0000', 1, 3),
    ('Zalo', 'https://zalo.me/yourphone', 'fas fa-comment-dots', '#0068FF', 1, 4),
]

# Xóa dữ liệu cũ và thêm mới
cursor.execute('DELETE FROM social_chat')
cursor.executemany('''
    INSERT INTO social_chat (platform, link, icon, color, enabled, position)
    VALUES (?, ?, ?, ?, ?, ?)
''', social_platforms)

conn.commit()
conn.close()

print("✅ Đã tạo bảng social_chat và thêm dữ liệu mẫu!")
print("📱 4 nền tảng: Messenger, TikTok, YouTube, Zalo")
