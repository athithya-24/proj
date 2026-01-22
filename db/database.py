import sqlite3
import pandas as pd
from datetime import datetime

DB_NAME = "booking_assistant.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Create Customers Table
    c.execute('''CREATE TABLE IF NOT EXISTS customers
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT,
                  email TEXT,
                  phone TEXT)''')
    
    # Create Bookings Table
    c.execute('''CREATE TABLE IF NOT EXISTS bookings
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  customer_id INTEGER,
                  booking_type TEXT,
                  booking_date TEXT,
                  booking_time TEXT,
                  status TEXT,
                  created_at TEXT,
                  FOREIGN KEY(customer_id) REFERENCES customers(id))''')
    
    conn.commit()
    conn.close()

def add_booking(name, email, phone, b_type, date, time):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Check if customer exists, else create
    c.execute("SELECT id FROM customers WHERE email = ?", (email,))
    cust = c.fetchone()
    
    if cust:
        cust_id = cust[0]
    else:
        c.execute("INSERT INTO customers (name, email, phone) VALUES (?, ?, ?)", 
                  (name, email, phone))
        cust_id = c.lastrowid
    
    # Insert Booking
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute('''INSERT INTO bookings (customer_id, booking_type, booking_date, booking_time, status, created_at)
                 VALUES (?, ?, ?, ?, ?, ?)''', 
              (cust_id, b_type, date, time, "Confirmed", created_at))
    
    booking_id = c.lastrowid
    conn.commit()
    conn.close()
    return booking_id

def get_all_bookings():
    conn = sqlite3.connect(DB_NAME)
    query = """
    SELECT b.id, c.name, c.email, b.booking_type, b.booking_date, b.booking_time, b.status
    FROM bookings b
    JOIN customers c ON b.customer_id = c.id
    ORDER BY b.id DESC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df