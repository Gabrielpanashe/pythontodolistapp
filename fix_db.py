
import sqlite3
import os
from datetime import datetime

DB_NAME = 'tasks.db'

def fix_db():
    if not os.path.exists(DB_NAME):
        print("Database does not exist yet.")
        return

    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # Check current columns
        cursor.execute('PRAGMA table_info(tasks)')
        columns = [info[1] for info in cursor.fetchall()]
        print(f"Current columns: {columns}")
        
        # Migration: Add completed
        if 'completed' not in columns:
            print("Adding 'completed' column...")
            cursor.execute('ALTER TABLE tasks ADD COLUMN completed BOOLEAN NOT NULL DEFAULT 0')
            
        # Migration: Add created_at (Safe way)
        if 'created_at' not in columns:
            print("Adding 'created_at' column...")
            cursor.execute('ALTER TABLE tasks ADD COLUMN created_at TIMESTAMP')
            # Update existing records
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            cursor.execute('UPDATE tasks SET created_at = ? WHERE created_at IS NULL', (now,))
            
        # Migration: Add priority
        if 'priority' not in columns:
            print("Adding 'priority' column...")
            cursor.execute("ALTER TABLE tasks ADD COLUMN priority TEXT DEFAULT 'medium'")
            
        # Migration: Add due_date
        if 'due_date' not in columns:
            print("Adding 'due_date' column...")
            cursor.execute('ALTER TABLE tasks ADD COLUMN due_date TEXT')
            
        conn.commit()
        print("Database fixed successfully!")
        
    except Exception as e:
        print(f"Error fixing database: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    fix_db()
