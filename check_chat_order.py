import sqlite3

conn = sqlite3.connect('shop.db')
c = conn.cursor()

c.execute('SELECT id, platform, position, enabled FROM social_chat ORDER BY position')
print('Current chat order:')
for row in c.fetchall():
    print(f'ID: {row[0]}, Platform: {row[1]}, Position: {row[2]}, Enabled: {row[3]}')

conn.close()
