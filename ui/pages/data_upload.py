"""
QueryGenius AI - Data Upload Module
Secure CSV and Excel upload, preview, cleaning and SQLite import.
"""

import hashlib
import sqlite3
import streamlit as st
import pandas as pd

from io import BytesIO
from core.data_processor import DataProcessor
from database.db_manager import db_manager


EXPECTED_COLUMNS = [
    "transaction_id",
    "transaction_date",
    "customer_id",
    "customer_name",
    "gender",
    "age",
    "city",
    "state",
    "region",
    "product_id",
    "product_name",
    "category",
    "sub_category",
    "quantity",
    "unit_price",
    "discount",
    "total_amount",
    "payment_method",
    "order_status",
    "sales_channel"
]


def normalize_columns(dataframe):
    """Normalize uploaded column names."""

    dataframe = dataframe.copy()

    dataframe.columns = (
        dataframe.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r"\s+", "_", regex=True)
    )

    return dataframe


def validate_columns(dataframe):
    """Check required database columns."""

    missing = [
        col for col in EXPECTED_COLUMNS
        if col not in dataframe.columns
    ]

    extra = [
        col for col in dataframe.columns
        if col not in EXPECTED_COLUMNS
    ]

    return missing, extra


def validate_data(dataframe):
    """Validate uploaded sales records."""

    dataframe = normalize_columns(dataframe)

    missing, extra = validate_columns(dataframe)

    if missing:
        raise ValueError(
            "Missing columns: " + ", ".join(missing)
        )

    if extra:
        raise ValueError(
            "Unexpected columns: " + ", ".join(extra)
        )

    dataframe = dataframe[EXPECTED_COLUMNS].copy()

    integer_columns = [
        "transaction_id",
        "age",
        "quantity"
    ]

    decimal_columns = [
        "unit_price",
        "discount",
        "total_amount"
    ]

    for column in integer_columns:

        dataframe[column] = pd.to_numeric(
            dataframe[column],
            errors="raise"
        )

        non_null = dataframe[column].dropna()

        if not (non_null % 1 == 0).all():
            raise ValueError(
                f"{column} must contain whole numbers."
            )

    for column in decimal_columns:

        dataframe[column] = pd.to_numeric(
            dataframe[column],
            errors="raise"
        )

    if dataframe["transaction_id"].isna().any():
        raise ValueError(
            "Transaction IDs cannot be empty."
        )

    if (dataframe["transaction_id"] <= 0).any():
        raise ValueError(
            "Transaction IDs must be positive."
        )

    if dataframe["transaction_id"].duplicated().any():
        raise ValueError(
            "Duplicate Transaction IDs found in uploaded file."
        )

    if dataframe["quantity"].isna().any():
        raise ValueError("Quantity cannot be empty.")

    if (dataframe["quantity"] <= 0).any():
        raise ValueError(
            "Quantity must be greater than zero."
        )

    if dataframe["age"].dropna().lt(0).any():
        raise ValueError("Age cannot be negative.")

    required_columns = [
        "transaction_date",
        "customer_id",
        "customer_name",
        "product_name"
    ]

    for column in required_columns:

        if dataframe[column].isna().any():
            raise ValueError(
                f"{column} cannot contain missing values."
            )

        if dataframe[column].astype(str).str.strip().eq("").any():
            raise ValueError(
                f"{column} cannot contain empty text."
            )

    for column in decimal_columns:

        if dataframe[column].isna().any():
            raise ValueError(
                f"{column} cannot contain missing values."
            )

        if (dataframe[column] < 0).any():
            raise ValueError(
                f"{column} cannot contain negative values."
            )

    dataframe["transaction_date"] = (
        pd.to_datetime(
            dataframe["transaction_date"],
            errors="raise"
        ).dt.strftime("%Y-%m-%d")
    )

    dataframe["transaction_id"] = (
        dataframe["transaction_id"].astype("int64")
    )

    dataframe["quantity"] = (
        dataframe["quantity"].astype("int64")
    )

    return dataframe


def convert_for_sqlite(dataframe):
    """Convert Pandas values into SQLite-compatible values."""

    records = []

    for row in dataframe.to_dict(orient="records"):

        clean_row = []

        for value in row.values():

            if pd.isna(value):
                clean_row.append(None)

            elif hasattr(value, "item"):
                clean_row.append(value.item())

            else:
                clean_row.append(value)

        records.append(tuple(clean_row))

    return records


def import_into_database(dataframe):
    """Safely append records into SQLite database."""

    dataframe = validate_data(dataframe)

    records = convert_for_sqlite(dataframe)

    columns_sql = ", ".join(EXPECTED_COLUMNS)

    placeholders = ", ".join(["?"] * len(EXPECTED_COLUMNS))

    query = f"""
        INSERT INTO sales_transactions ({columns_sql})
        VALUES ({placeholders})
    """

    try:

        with db_manager.get_connection() as connection:

            existing_ids = {
                row[0]
                for row in connection.execute(
                    """
                    SELECT transaction_id
                    FROM sales_transactions
                    """
                ).fetchall()
            }

            uploaded_ids = set(
                dataframe["transaction_id"].tolist()
            )

            duplicate_ids = existing_ids.intersection(
                uploaded_ids
            )

            if duplicate_ids:

                sample_ids = sorted(duplicate_ids)[:10]

                raise ValueError(
                    "Transaction IDs already exist in database: "
                    + ", ".join(map(str, sample_ids))
                )

            connection.executemany(query, records)

        return len(records)

    except (sqlite3.Error, ValueError):
        raise


def render_data_upload():

    st.markdown("## 📤 Data Upload")

    st.caption(
        "Upload, preview, clean and import your business data."
    )

    st.markdown("---")

    uploaded_file = st.file_uploader(
        "Choose CSV or Excel file",
        type=["csv", "xlsx", "xls"],
        help="Supported formats: CSV, XLSX and XLS"
    )

    if uploaded_file is None:

        st.info("Upload a file to get started.")

        col1, col2, col3 = st.columns(3)

        col1.metric("Supported Formats", "3")
        col2.metric("Database Columns", "20")
        col3.metric("Import Mode", "Append")

        st.markdown("### Upload Instructions")

        st.write("1. Select your CSV or Excel file.")
        st.write("2. Preview the uploaded records.")
        st.write("3. Review missing and duplicate values.")
        st.write("4. Clean the data if required.")
        st.write("5. Import valid records into SQLite.")

        return

    file_bytes = uploaded_file.getvalue()

    if len(file_bytes) == 0:

        st.error("The uploaded file is empty.")
        return

    if len(file_bytes) > 50 * 1024 * 1024:

        st.error("Maximum upload size is 50 MB.")
        return

    file_hash = hashlib.sha256(file_bytes).hexdigest()

    previous_hash = st.session_state.get(
        "upload_file_hash"
    )

    if previous_hash != file_hash:

        st.session_state.pop(
            "upload_cleaned_data",
            None
        )

        st.session_state["upload_file_hash"] = file_hash

    try:

        if uploaded_file.name.lower().endswith(".csv"):

            dataframe = pd.read_csv(
                BytesIO(file_bytes)
            )

        else:

            dataframe = pd.read_excel(
                BytesIO(file_bytes)
            )

        if dataframe.empty:

            st.error("No records found in uploaded file.")
            return

        st.success(
            f"Successfully loaded: {uploaded_file.name}"
        )

    except Exception as error:

        st.error(f"File loading failed: {error}")
        return

    st.markdown("---")
    st.markdown("### 📊 Upload Summary")

    total_rows = len(dataframe)

    total_columns = len(dataframe.columns)

    missing_values = int(
        dataframe.isna().sum().sum()
    )

    duplicate_rows = int(
        dataframe.duplicated().sum()
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Rows", f"{total_rows:,}")
    c2.metric("Total Columns", total_columns)
    c3.metric("Missing Values", missing_values)
    c4.metric("Duplicate Rows", duplicate_rows)

    st.markdown("---")
    st.markdown("### 👀 Data Preview")

    st.dataframe(
        dataframe.head(100),
        width="stretch",
        hide_index=True
    )

    st.caption(
        f"Showing first {min(100, total_rows)} "
        f"of {total_rows:,} records."
    )

    st.markdown("---")
    st.markdown("### 🔍 Column Information")

    column_info = DataProcessor.get_column_info(
        dataframe
    )

    st.dataframe(
        column_info,
        width="stretch",
        hide_index=True
    )

    st.markdown("---")
    st.markdown("### 🧹 Data Cleaning")

    remove_duplicates = st.checkbox(
        "Remove duplicate records",
        value=True
    )

    fill_missing = st.checkbox(
        "Fill missing values",
        value=True
    )

    if st.button(
        "Clean Data",
        type="primary",
        width="stretch"
    ):

        try:

            normalized = normalize_columns(dataframe)

            missing, extra = validate_columns(normalized)

            if missing or extra:

                raise ValueError(
                    "Uploaded file must contain exactly "
                    "the 20 required database columns."
                )

            if normalized["transaction_id"].isna().any():

                raise ValueError(
                    "Transaction IDs cannot be missing. "
                    "Please correct them before cleaning."
                )

            cleaned = DataProcessor.clean_data(
                dataframe,
                remove_duplicates=remove_duplicates,
                fill_missing=fill_missing
            )

            st.session_state["upload_cleaned_data"] = (
                cleaned.copy()
            )

            st.success(
                "Data cleaning completed!"
            )

            st.metric(
                "Records After Cleaning",
                f"{len(cleaned):,}"
            )

            st.dataframe(
                cleaned.head(100),
                width="stretch",
                hide_index=True
            )

        except Exception as error:

            st.error(
                f"Data cleaning failed: {error}"
            )

    st.markdown("---")
    st.markdown("### 💾 Import into Database")

    st.warning(
        "New records will be appended. "
        "Existing database records will not be deleted."
    )

    source = st.session_state.get(
        "upload_cleaned_data",
        dataframe
    )

    st.info(
        f"Records ready for import: {len(source):,}"
    )

    if st.button(
        "Import Data into Database",
        type="primary",
        width="stretch"
    ):

        try:

            imported_count = import_into_database(
                source.copy()
            )

            total_records = (
                db_manager.get_table_row_count(
                    "sales_transactions"
                )
            )

            st.success(
                f"Successfully imported "
                f"{imported_count:,} records!"
            )

            st.metric(
                "Total Database Records",
                f"{total_records:,}"
            )

            st.balloons()

            st.session_state.pop(
                "upload_cleaned_data",
                None
            )

        except Exception as error:

            st.error(
                f"Database import failed: {error}"
            )


def show_data_upload():

    render_data_upload()