import sqlite3

# Database create/connect
conn = sqlite3.connect('sales.db')

cursor = conn.cursor()

# Create Sales Table
cursor.execute('''
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT,
    quantity INTEGER,
    price REAL,
    sale_date TEXT
)
''')

conn.commit()
conn.close()

print("Database and table created successfully!")