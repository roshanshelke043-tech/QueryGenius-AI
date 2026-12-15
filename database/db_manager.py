"""
QueryGenius AI - Database Manager
Handles SQLite database creation, connections and data operations.
"""

import sqlite3
from pathlib import Path
from contextlib import contextmanager
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_DIR = PROJECT_ROOT / "database"
DATABASE_PATH = DATABASE_DIR / "business_sales.db"


class DatabaseManager:
    """Manages SQLite database operations."""

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = Path(db_path) if db_path else DATABASE_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def get_connection(self, read_only: bool = False):
        """Create and safely close a database connection."""
        connection = None

        try:
            if read_only:
                uri = f"{self.db_path.resolve().as_uri()}?mode=ro"
                connection = sqlite3.connect(uri, uri=True)
            else:
                connection = sqlite3.connect(str(self.db_path))

            connection.row_factory = sqlite3.Row
            yield connection

            if not read_only:
                connection.commit()

        except sqlite3.Error:
            if connection and not read_only:
                connection.rollback()
            raise

        finally:
            if connection:
                connection.close()

    def initialize_database(self):
        """Create the sales transactions table."""
        create_table_query = """
        CREATE TABLE IF NOT EXISTS sales_transactions (
            transaction_id INTEGER PRIMARY KEY,
            transaction_date TEXT NOT NULL,
            customer_id TEXT NOT NULL,
            customer_name TEXT NOT NULL,
            gender TEXT,
            age INTEGER,
            city TEXT,
            state TEXT,
            region TEXT,
            product_id TEXT,
            product_name TEXT NOT NULL,
            category TEXT,
            sub_category TEXT,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            discount REAL DEFAULT 0,
            total_amount REAL NOT NULL,
            payment_method TEXT,
            order_status TEXT,
            sales_channel TEXT
        );
        """

        with self.get_connection() as connection:
            connection.execute(create_table_query)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_sales_date
                ON sales_transactions(transaction_date)
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_sales_category
                ON sales_transactions(category)
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_sales_city
                ON sales_transactions(city)
            """)

        return True

    def execute_query(self, query: str, params: tuple = ()):
        """Execute a database query and return affected rows."""
        with self.get_connection() as connection:
            cursor = connection.execute(query, params)
            return cursor.rowcount

    def fetch_all(self, query: str, params: tuple = ()):
        """Fetch all matching records."""
        with self.get_connection(read_only=True) as connection:
            cursor = connection.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def fetch_one(self, query: str, params: tuple = ()):
        """Fetch one matching record."""
        with self.get_connection(read_only=True) as connection:
            cursor = connection.execute(query, params)
            row = cursor.fetchone()
            return dict(row) if row else None

    def table_exists(self, table_name: str) -> bool:
        """Check whether a table exists."""
        result = self.fetch_one(
            """
            SELECT name FROM sqlite_master
            WHERE type = ? AND name = ?
            """,
            ("table", table_name)
        )
        return result is not None

    def get_table_names(self):
        """Return all user-created table names."""
        results = self.fetch_all("""
            SELECT name FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)
        return [row["name"] for row in results]

    def get_table_columns(self, table_name: str):
        """Return column details for an existing table."""
        if not self.table_exists(table_name):
            raise ValueError(f"Table does not exist: {table_name}")

        # Table name is validated against SQLite metadata.
        with self.get_connection(read_only=True) as connection:
            cursor = connection.execute(
                f"PRAGMA table_info('{table_name}')"
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_table_row_count(self, table_name: str) -> int:
        """Return the number of records in a table."""
        if not self.table_exists(table_name):
            raise ValueError(f"Table does not exist: {table_name}")

        with self.get_connection(read_only=True) as connection:
            cursor = connection.execute(
                f'SELECT COUNT(*) FROM "{table_name}"'
            )
            return cursor.fetchone()[0]

    def get_database_info(self):
        """Return basic database information."""
        tables = self.get_table_names()

        return {
            "database_path": str(self.db_path),
            "database_exists": self.db_path.exists(),
            "tables": tables,
            "table_count": len(tables),
            "sales_record_count": (
                self.get_table_row_count("sales_transactions")
                if "sales_transactions" in tables else 0
            )
        }


# Default database manager instance
db_manager = DatabaseManager()