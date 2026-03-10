import sqlite3
import os

db_name = "ghmc_grievance.db"

def add_address_column():
    conn = sqlite3.connect(db_name)
    c = conn.cursor()
    
    try:
        # Check if column exists
        c.execute("PRAGMA table_info(complaints)")
        columns = [info[1] for info in c.fetchall()]
        
        if 'address' not in columns:
            print("Adding 'address' column to complaints table...")
            c.execute("ALTER TABLE complaints ADD COLUMN address TEXT")
            conn.commit()
            print("Column added successfully.")
        else:
            print("'address' column already exists.")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    if os.path.exists(db_name):
        add_address_column()
    else:
        print(f"Database {db_name} not found.")
