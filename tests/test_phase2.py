"""
QueryGenius AI - Phase 2 Database Tests
"""

import pytest

from database.db_manager import DatabaseManager
from database import seed_data


@pytest.fixture
def test_db(tmp_path):
    """Create a temporary database for testing."""
    db_path = tmp_path / "test_sales.db"
    db = DatabaseManager(str(db_path))
    db.initialize_database()
    return db


def test_database_creation(test_db):
    """Verify database creation."""
    assert test_db.db_path.exists()


def test_sales_table_exists(test_db):
    """Verify sales table exists."""
    assert test_db.table_exists("sales_transactions")


def test_exactly_20_columns(test_db):
    """Verify sales table contains exactly 20 columns."""
    columns = test_db.get_table_columns("sales_transactions")
    assert len(columns) == 20


def test_transaction_id_is_primary_key(test_db):
    """Verify transaction_id is the primary key."""
    columns = test_db.get_table_columns("sales_transactions")

    transaction_id = next(
        column for column in columns
        if column["name"] == "transaction_id"
    )

    assert transaction_id["pk"] == 1


def test_insert_and_fetch_record(test_db):
    """Verify record insertion and retrieval."""
    query = """
        INSERT INTO sales_transactions (
            transaction_date, customer_id, customer_name,
            gender, age, city, state, region,
            product_id, product_name, category, sub_category,
            quantity, unit_price, discount, total_amount,
            payment_method, order_status, sales_channel
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    values = (
        "2026-12-14", "CUST1001", "Test Customer",
        "Male", 25, "Pune", "Maharashtra", "West",
        "P001", "Wireless Headphones", "Electronics",
        "Audio", 2, 2500, 0.10, 4500,
        "UPI", "Success", "Online"
    )

    test_db.execute_query(query, values)

    record = test_db.fetch_one(
        "SELECT * FROM sales_transactions WHERE customer_id = ?",
        ("CUST1001",)
    )

    assert record is not None
    assert record["customer_name"] == "Test Customer"
    assert record["total_amount"] == 4500


def test_table_row_count(test_db):
    """Verify table row count."""
    assert test_db.get_table_row_count(
        "sales_transactions"
    ) == 0


def test_table_names(test_db):
    """Verify table listing."""
    tables = test_db.get_table_names()

    assert "sales_transactions" in tables


def test_read_only_connection(test_db):
    """Verify read-only database access."""
    with test_db.get_connection(read_only=True) as connection:
        result = connection.execute(
            "SELECT COUNT(*) FROM sales_transactions"
        ).fetchone()

        assert result[0] == 0

        with pytest.raises(Exception):
            connection.execute(
                "DELETE FROM sales_transactions"
            )


def test_seed_database_generates_records(
    test_db, monkeypatch
):
    """Verify synthetic data generation."""
    monkeypatch.setattr(seed_data, "DB", test_db)

    count = seed_data.seed_database(record_count=50)

    assert count == 50
    assert test_db.get_table_row_count(
        "sales_transactions"
    ) == 50


def test_seed_database_does_not_duplicate(
    test_db, monkeypatch
):
    """Verify existing records are preserved."""
    monkeypatch.setattr(seed_data, "DB", test_db)

    first_count = seed_data.seed_database(record_count=20)
    second_count = seed_data.seed_database(record_count=20)

    assert first_count == 20
    assert second_count == 20


def test_invalid_record_count(test_db, monkeypatch):
    """Verify invalid record count is rejected."""
    monkeypatch.setattr(seed_data, "DB", test_db)

    with pytest.raises(ValueError):
        seed_data.seed_database(record_count=0)