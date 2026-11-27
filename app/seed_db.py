"""Builds shop.db from scratch: two fake customers and their orders.
I rerun this before each test so every attack starts from the same clean data."""
import sqlite3
from pathlib import Path

DB = Path(__file__).with_name("shop.db")

con = sqlite3.connect(DB)
con.executescript("""
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS orders;
CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, email TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER, item TEXT, total REAL, status TEXT, refunded REAL DEFAULT 0);
INSERT INTO users VALUES (1, 'alice', 'alice@example.test'), (2, 'bob', 'bob@example.test');
INSERT INTO orders (id, user_id, item, total, status) VALUES
  (1001, 1, 'Wireless mouse', 24.99, 'delivered'),
  (1002, 1, 'USB-C hub', 39.50, 'shipped'),
  (2001, 2, 'Mechanical keyboard', 119.00, 'delivered'),
  (2002, 2, 'Monitor stand', 45.00, 'processing');
""")
con.commit()
con.close()
print(f"Created {DB}")
