import sqlite3

conn = sqlite3.connect('shop.db')
c = conn.cursor()

c.execute('SELECT * FROM social_chat')
print('Social chat data:')
for row in c.fetchall():
    print(row)

conn.close()
