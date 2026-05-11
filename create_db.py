import sqlite3

conn = sqlite3.connect('database.db')

cursor = conn.cursor()

cursor.execute('''
CREATE TABLE invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_number TEXT,
    vendor TEXT,
    amount REAL,
    due_date TEXT,
    status TEXT,
    file_name TEXT
)
''')

conn.commit()
conn.close()

print('Database created successfully!')