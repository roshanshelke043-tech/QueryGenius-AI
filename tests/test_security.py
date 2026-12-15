import pytest

from security.sql_validator import SQLValidator


@pytest.mark.parametrize(
    "query",
    [
        "SELECT * FROM sales_transactions",
        "SELECT COUNT(*) FROM sales_transactions",
        "SELECT city, SUM(total_amount) FROM sales_transactions GROUP BY city",
        "SELECT * FROM sales_transactions WHERE total_amount > 1000;",
        "WITH sales AS (SELECT * FROM sales_transactions) SELECT * FROM sales",
    ],
)
def test_valid_select_queries(query):
    is_valid, message = SQLValidator.validate(query)

    assert is_valid is True
    assert message == "Query validated successfully."


@pytest.mark.parametrize(
    "query",
    [
        "",
        "DROP TABLE sales_transactions",
        "DELETE FROM sales_transactions",
        "UPDATE sales_transactions SET city='Pune'",
        "INSERT INTO sales_transactions VALUES (1)",
        "ALTER TABLE sales_transactions ADD COLUMN test TEXT",
        "PRAGMA table_info(sales_transactions)",
        "SELECT * FROM sales_transactions; DROP TABLE sales_transactions",
        "SELECT load_extension('malicious.dll')",
        "SELECT * FROM sales_transactions WHERE 1=1; DELETE FROM sales_transactions",
    ],
)
def test_dangerous_queries_are_blocked(query):
    is_valid, message = SQLValidator.validate(query)

    assert is_valid is False
    assert message != "Query validated successfully."


def test_sql_comments_are_handled():
    query = "SELECT * FROM sales_transactions -- safe comment"

    is_valid, message = SQLValidator.validate(query)

    assert is_valid is True


def test_comment_only_query_is_blocked():
    is_valid, message = SQLValidator.validate("-- only comment")

    assert is_valid is False


def test_non_string_query_is_blocked():
    is_valid, message = SQLValidator.validate(None)

    assert is_valid is False