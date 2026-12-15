import pytest
from unittest.mock import Mock, patch

from core.ai_engine import AIEngine


@pytest.fixture
def ai_engine():
    """Create AIEngine with a mocked Gemini client."""

    with patch("core.ai_engine.genai.Client") as mock_client:

        engine = AIEngine(
            api_key="test-api-key",
            model="gemini-2.5-flash"
        )

        engine.client = mock_client.return_value

        yield engine


def test_database_schema(ai_engine):

    schema = ai_engine.get_database_schema()

    assert "sales_transactions" in schema
    assert "transaction_id" in schema
    assert "total_amount" in schema


def test_generate_sql(ai_engine):

    mock_response = Mock()
    mock_response.text = (
        "SELECT COUNT(*) FROM sales_transactions"
    )

    ai_engine.client.models.generate_content.return_value = (
        mock_response
    )

    sql = ai_engine.generate_sql(
        "How many transactions are there?"
    )

    assert sql.startswith("SELECT")
    assert "sales_transactions" in sql


def test_generate_sql_rejects_invalid_query(ai_engine):

    mock_response = Mock()
    mock_response.text = "DROP TABLE sales_transactions"

    ai_engine.client.models.generate_content.return_value = (
        mock_response
    )

    with pytest.raises(ValueError):

        ai_engine.generate_sql(
            "Delete all transactions"
        )


def test_generate_sql_rejects_empty_question(ai_engine):

    with pytest.raises(ValueError):

        ai_engine.generate_sql("")


def test_execute_sql(ai_engine):

    results = ai_engine.execute_sql(
        "SELECT COUNT(*) FROM sales_transactions"
    )

    assert len(results) == 1
    assert results[0][0] >= 1500


def test_execute_sql_blocks_delete(ai_engine):

    with pytest.raises(ValueError):

        ai_engine.execute_sql(
            "DELETE FROM sales_transactions"
        )


def test_generate_insights(ai_engine):

    mock_response = Mock()
    mock_response.text = (
        "Total sales transactions are 1500."
    )

    ai_engine.client.models.generate_content.return_value = (
        mock_response
    )

    insights = ai_engine.generate_insights(
        "How many transactions?",
        "SELECT COUNT(*) FROM sales_transactions",
        [(1500,)]
    )

    assert "1500" in insights


def test_ask_complete_workflow(ai_engine):

    with patch.object(
        ai_engine,
        "generate_sql",
        return_value="SELECT COUNT(*) FROM sales_transactions"
    ):

        with patch.object(
            ai_engine,
            "execute_sql",
            return_value=[(1500,)]
        ):

            with patch.object(
                ai_engine,
                "generate_insights",
                return_value="There are 1500 transactions."
            ):

                result = ai_engine.ask(
                    "How many transactions are there?"
                )

    assert result["success"] is True
    assert result["total_records"] == 1
    assert result["results"] == [(1500,)]
    assert "1500" in result["insights"]