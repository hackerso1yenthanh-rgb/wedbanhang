"""
Add OAuth columns to users table
"""
import sqlite3

def add_oauth_columns():
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    try:
        # Check if columns already exist
        cursor.execute("PRAGMA table_info(users)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'oauth_provider' not in columns:
            cursor.execute("ALTER TABLE users ADD COLUMN oauth_provider TEXT")
            print("✓ Added oauth_provider column")
        else:
            print("✓ oauth_provider column already exists")
        
        if 'oauth_id' not in columns:
            cursor.execute("ALTER TABLE users ADD COLUMN oauth_id TEXT")
            print("✓ Added oauth_id column")
        else:
            print("✓ oauth_id column already exists")
        
        # Create index for faster OAuth lookups
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_oauth_provider_id 
            ON users(oauth_provider, oauth_id)
        """)
        print("✓ Created index on oauth_provider and oauth_id")
        
        conn.commit()
        print("\n✓ OAuth columns added successfully!")
        
    except Exception as e:
        print(f"✗ Error: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == '__main__':
    add_oauth_columns()
