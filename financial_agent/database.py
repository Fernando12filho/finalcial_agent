"""
Database models and initialization for the financial agent.
"""
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional
import os

DB_PATH = Path.home() / ".finance-agent" / "finance.db"

def init_db():
    """Initialize database with normalized schema."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    
    # Create accounts table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bank_name TEXT NOT NULL,
            account_type TEXT NOT NULL,
            account_number TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create categories table (with hierarchy support)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            parent_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (parent_id) REFERENCES categories(id)
        )
    """)
    
    # Create transactions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            amount REAL NOT NULL,
            merchant TEXT,
            category_id INTEGER,
            is_validated BOOLEAN DEFAULT 0,
            confidence REAL DEFAULT 0.0,
            metadata TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (account_id) REFERENCES accounts(id),
            FOREIGN KEY (category_id) REFERENCES categories(id)
        )
    """)
    
    # Create parsing_rules table (for learning from bank formats)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS parsing_rules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bank_name TEXT NOT NULL,
            pattern TEXT,
            date_format TEXT,
            column_mapping TEXT,
            confidence REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create validation_log table (audit trail)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS validation_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_id INTEGER NOT NULL,
            field_name TEXT,
            old_value TEXT,
            new_value TEXT,
            changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (transaction_id) REFERENCES transactions(id)
        )
    """)
    
    # Create default categories
    default_categories = [
        ("Food & Dining", None),
        ("Groceries", 1),
        ("Coffee & Cafes", 1),
        ("Restaurants", 1),
        ("Transportation", None),
        ("Gas", 5),
        ("Parking", 5),
        ("Uber/Lyft", 5),
        ("Shopping", None),
        ("Clothing", 8),
        ("Electronics", 8),
        ("Entertainment", None),
        ("Movies", 11),
        ("Music", 11),
        ("Games", 11),
        ("Utilities", None),
        ("Groceries", None),
        ("Healthcare", None),
        ("Other", None),
    ]
    
    cursor.execute("SELECT COUNT(*) FROM categories")
    if cursor.fetchone()[0] == 0:
        for name, parent_id in default_categories:
            cursor.execute(
                "INSERT OR IGNORE INTO categories (name, parent_id) VALUES (?, ?)",
                (name, parent_id)
            )
    
    conn.commit()
    conn.close()


def get_db():
    """Get database connection."""
    return sqlite3.connect(str(DB_PATH))


def add_account(bank_name: str, account_type: str, account_number: Optional[str] = None) -> int:
    """Add a new account."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO accounts (bank_name, account_type, account_number) VALUES (?, ?, ?)",
        (bank_name, account_type, account_number)
    )
    conn.commit()
    account_id = cursor.lastrowid
    conn.close()
    return account_id


def add_transaction(
    account_id: int,
    date: str,
    amount: float,
    merchant: str,
    category_id: Optional[int] = None,
    confidence: float = 0.0,
    metadata: Optional[str] = None
) -> int:
    """Add a new transaction."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO transactions 
           (account_id, date, amount, merchant, category_id, confidence, metadata)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (account_id, date, amount, merchant, category_id, confidence, metadata)
    )
    conn.commit()
    txn_id = cursor.lastrowid
    conn.close()
    return txn_id


def get_transactions(account_id: Optional[int] = None, limit: int = 100):
    """Get transactions, optionally filtered by account."""
    conn = get_db()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    if account_id:
        cursor.execute("""
            SELECT t.*, c.name as category_name
            FROM transactions t
            LEFT JOIN categories c ON t.category_id = c.id
            WHERE t.account_id = ?
            ORDER BY t.date DESC
            LIMIT ?
        """, (account_id, limit))
    else:
        cursor.execute("""
            SELECT t.*, c.name as category_name
            FROM transactions t
            LEFT JOIN categories c ON t.category_id = c.id
            ORDER BY t.date DESC
            LIMIT ?
        """, (limit,))
    
    transactions = cursor.fetchall()
    conn.close()
    return transactions


def update_transaction(txn_id: int, category_id: Optional[int] = None, is_validated: bool = False):
    """Update transaction category and mark as validated."""
    conn = get_db()
    cursor = conn.cursor()
    
    if category_id is not None:
        cursor.execute(
            "UPDATE transactions SET category_id = ?, is_validated = ? WHERE id = ?",
            (category_id, is_validated, txn_id)
        )
    else:
        cursor.execute(
            "UPDATE transactions SET is_validated = ? WHERE id = ?",
            (is_validated, txn_id)
        )
    
    conn.commit()
    conn.close()


def get_category_by_name(category_name: str) -> Optional[int]:
    """Get category ID by name."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM categories WHERE name = ?", (category_name,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None


def list_categories():
    """List all categories."""
    conn = get_db()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, parent_id FROM categories ORDER BY id")
    categories = cursor.fetchall()
    conn.close()
    return categories


if __name__ == "__main__":
    init_db()
    print(f"Database initialized at {DB_PATH}")
