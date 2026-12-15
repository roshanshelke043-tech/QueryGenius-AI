import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any


class DataProcessor:
    """
    Handles CSV/Excel importing, cleaning and data analysis.
    """

    SUPPORTED_FORMATS = {".csv", ".xlsx", ".xls"}

    @staticmethod
    def load_file(file_path) -> pd.DataFrame:
        """Load CSV or Excel file into a DataFrame."""

        path = Path(file_path)
        extension = path.suffix.lower()

        if extension not in DataProcessor.SUPPORTED_FORMATS:
            raise ValueError(
                "Unsupported file format. Use CSV, XLSX or XLS."
            )

        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        if extension == ".csv":
            return pd.read_csv(path)

        return pd.read_excel(path)

    @staticmethod
    def clean_data(
        dataframe: pd.DataFrame,
        remove_duplicates: bool = True,
        fill_missing: bool = True
    ) -> pd.DataFrame:
        """Clean column names, missing values and duplicate rows."""

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a pandas DataFrame.")

        df = dataframe.copy()

        # Standardize column names.
        df.columns = (
            df.columns.astype(str)
            .str.strip()
            .str.lower()
            .str.replace(r"\s+", "_", regex=True)
        )

        # Replace infinite values with NaN.
        df = df.replace([np.inf, -np.inf], np.nan)

        # Remove fully empty rows and columns.
        df = df.dropna(how="all")
        df = df.dropna(axis=1, how="all")

        # Remove duplicate records.
        if remove_duplicates:
            df = df.drop_duplicates()

        # Fill missing values.
        if fill_missing:
            for column in df.columns:

                if pd.api.types.is_numeric_dtype(df[column]):
                    median_value = df[column].median()

                    if pd.notna(median_value):
                        df[column] = df[column].fillna(median_value)

                else:
                    mode_values = df[column].mode(dropna=True)

                    if not mode_values.empty:
                        df[column] = df[column].fillna(
                            mode_values.iloc[0]
                        )
                    else:
                        df[column] = df[column].fillna("Unknown")

        return df.reset_index(drop=True)

    @staticmethod
    def get_data_summary(dataframe: pd.DataFrame) -> Dict[str, Any]:
        """Generate a summary of the dataset."""

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a pandas DataFrame.")

        numeric_columns = dataframe.select_dtypes(
            include=np.number
        ).columns.tolist()

        categorical_columns = dataframe.select_dtypes(
    include=["object", "category", "str"]
).columns.tolist()

        return {
            "total_rows": int(dataframe.shape[0]),
            "total_columns": int(dataframe.shape[1]),
            "column_names": dataframe.columns.tolist(),
            "missing_values": int(dataframe.isna().sum().sum()),
            "duplicate_rows": int(dataframe.duplicated().sum()),
            "numeric_columns": numeric_columns,
            "categorical_columns": categorical_columns,
            "memory_usage_kb": round(
                dataframe.memory_usage(deep=True).sum() / 1024, 2
            ),
            "statistics": dataframe.describe(
                include="all"
            ).to_dict()
        }

    @staticmethod
    def get_column_info(dataframe: pd.DataFrame) -> pd.DataFrame:
        """Return information about every column."""

        return pd.DataFrame({
            "Column": dataframe.columns,
            "Data Type": dataframe.dtypes.astype(str).values,
            "Missing Values": dataframe.isna().sum().values,
            "Unique Values": dataframe.nunique().values
        })

    @staticmethod
    def filter_data(
        dataframe: pd.DataFrame,
        column: str,
        value
    ) -> pd.DataFrame:
        """Filter records using an exact column value."""

        if column not in dataframe.columns:
            raise ValueError(f"Column not found: {column}")

        return dataframe[
            dataframe[column] == value
        ].copy()

    @staticmethod
    def get_numeric_summary(dataframe: pd.DataFrame) -> pd.DataFrame:
        """Generate numeric column statistics."""

        return dataframe.describe().T.reset_index().rename(
            columns={"index": "Column"}
        )