import sqlite3
import uuid
from datetime import datetime
from pathlib import Path


# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "orders.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id TEXT UNIQUE NOT NULL,
                customer_name TEXT NOT NULL,
                phone_number TEXT NOT NULL,
                product_name TEXT NOT NULL,
                total_amount REAL NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.commit()


def create_order(customer_name, phone_number, product_name, total_amount):

    order_id = "TC" + uuid.uuid4().hex[:8].upper()

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with get_connection() as conn:

        conn.execute("""
            INSERT INTO orders (
                order_id,
                customer_name,
                phone_number,
                product_name,
                total_amount,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            order_id,
            customer_name,
            phone_number,
            product_name,
            total_amount,
            "confirmed",
            created_at
        ))

        conn.commit()

    return {
        "success": True,
        "order_id": order_id,
        "customer_name": customer_name,
        "phone_number": phone_number,
        "product_name": product_name,
        "total_amount": total_amount,
        "status": "confirmed",
        "created_at": created_at
    }


def get_order(order_id):

    with get_connection() as conn:

        conn.row_factory = sqlite3.Row

        order = conn.execute(
            "SELECT * FROM orders WHERE order_id = ?",
            (order_id,)
        ).fetchone()

        return dict(order) if order else None


# Initialize database when this module is imported
initialize_database()