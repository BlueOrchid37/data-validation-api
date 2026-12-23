# This file does only one job: talk to the database.
# SQLite is a database stored in a single file. Nothing to install.
import sqlite3

DB_FILE = "products.db"


def run(sql, values=()):
    """Run one SQL command and return the rows it gives back."""
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row  # lets us read columns by name
    rows = connection.execute(sql, values).fetchall()
    connection.commit()  # save the changes
    connection.close()
    return [dict(row) for row in rows]


def create_table():
    run("""
        CREATE TABLE IF NOT EXISTS products (
            product_id TEXT PRIMARY KEY,
            name TEXT,
            price REAL,
            quantity INTEGER,
            email TEXT
        )
    """)


def get_all():
    return run("SELECT * FROM products")


def get_one(product_id):
    rows = run("SELECT * FROM products WHERE product_id = ?", (product_id,))
    return rows[0] if rows else None


def add(p):
    run("INSERT INTO products VALUES (?, ?, ?, ?, ?)",
        (p["product_id"], p["name"], float(p["price"]), int(p["quantity"]), p["email"]))


def update(p):
    run("UPDATE products SET name=?, price=?, quantity=?, email=? WHERE product_id=?",
        (p["name"], float(p["price"]), int(p["quantity"]), p["email"], p["product_id"]))


def delete(product_id):
    run("DELETE FROM products WHERE product_id = ?", (product_id,))
