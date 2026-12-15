import pandas as pd
import pytest

from core.data_processor import DataProcessor


def test_clean_column_names():
    df = pd.DataFrame({
        "Customer Name": ["Amit", "Rahul"],
        "Total Amount": [1000, 2000]
    })

    result = DataProcessor.clean_data(df)

    assert "customer_name" in result.columns
    assert "total_amount" in result.columns


def test_remove_duplicate_rows():
    df = pd.DataFrame({
        "name": ["Amit", "Amit", "Rahul"],
        "amount": [1000, 1000, 2000]
    })

    result = DataProcessor.clean_data(df)

    assert len(result) == 2


def test_fill_missing_numeric_values():
    df = pd.DataFrame({
        "amount": [100, None, 300],
        "city": ["Pune", "Mumbai", "Nashik"]
    })

    result = DataProcessor.clean_data(df)

    assert result["amount"].isna().sum() == 0
    assert result["amount"].iloc[1] == 200


def test_fill_missing_text_values():
    df = pd.DataFrame({
        "city": ["Pune", None, "Pune"],
        "amount": [1000, 2000, 3000]
    })

    result = DataProcessor.clean_data(df)

    assert result["city"].isna().sum() == 0
    assert result["city"].iloc[1] == "Pune"


def test_data_summary():
    df = pd.DataFrame({
        "name": ["Amit", "Rahul"],
        "amount": [1000, 2000]
    })

    summary = DataProcessor.get_data_summary(df)

    assert summary["total_rows"] == 2
    assert summary["total_columns"] == 2
    assert summary["missing_values"] == 0


def test_column_information():
    df = pd.DataFrame({
        "name": ["Amit", "Rahul"],
        "amount": [1000, 2000]
    })

    result = DataProcessor.get_column_info(df)

    assert len(result) == 2
    assert "Column" in result.columns
    assert "Data Type" in result.columns


def test_filter_data():
    df = pd.DataFrame({
        "city": ["Pune", "Mumbai", "Pune"],
        "amount": [1000, 2000, 3000]
    })

    result = DataProcessor.filter_data(df, "city", "Pune")

    assert len(result) == 2


def test_filter_invalid_column():
    df = pd.DataFrame({"city": ["Pune"]})

    with pytest.raises(ValueError):
        DataProcessor.filter_data(df, "country", "India")


def test_unsupported_file_format():
    with pytest.raises(ValueError):
        DataProcessor.load_file("sample.txt")


def test_invalid_dataframe():
    with pytest.raises(TypeError):
        DataProcessor.clean_data("invalid data")