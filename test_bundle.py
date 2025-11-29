import sqlite3

conn = sqlite3.connect('shop.db')
cursor = conn.cursor()

cursor.execute('''
    SELECT p.*, c.name as category_name, pb.bundle_price, pb.bundle_discount, pb.id as bundle_id
    FROM product_bundles pb
    JOIN products p ON pb.bundle_product_id = p.id
    LEFT JOIN categories c ON p.category_id = c.id
    WHERE pb.product_id = 52
    ORDER BY pb.display_order, pb.created_at
''')

bundles = cursor.fetchall()
print(f'Số bundles: {len(bundles)}')

if bundles:
    print(f'\nCột trong mỗi bundle ({len(bundles[0])} cột):')
    b = bundles[0]
    print(f'[0] ID: {b[0]}')
    print(f'[1] Name: {b[1]}')
    print(f'[2] Description: {b[2][:30] if b[2] else None}...')
    print(f'[3] Price: {b[3]}')
    print(f'[4] Image: {b[4]}')
    print(f'[5] Category_id: {b[5]}')
    print(f'[6] Stock: {b[6]}')
    print(f'[7] Created_at: {b[7]}')
    print(f'[8] Category_name: {b[8]}')
    print(f'[9] Bundle_price: {b[9]}')
    print(f'[10] Bundle_discount: {b[10]}')
    print(f'[11] Bundle_id: {b[11]}')
    
    print('\n--- Bundle thứ 2 ---')
    if len(bundles) > 1:
        b2 = bundles[1]
        print(f'[0] ID: {b2[0]}')
        print(f'[1] Name: {b2[1]}')
        print(f'[3] Price: {b2[3]}')
        print(f'[9] Bundle_price: {b2[9]}')
        print(f'[10] Bundle_discount: {b2[10]}')

conn.close()
