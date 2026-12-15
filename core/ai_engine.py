import os
import json
import re
import sqlite3
import time

from pathlib import Path
from typing import Dict, Any

from google import genai
from google.genai import errors

from security.sql_validator import SQLValidator


class AIEngine:
    """
    Gemini-powered AI engine for QueryGenius AI.
    Converts natural language questions into safe SQL queries.
    """

    def __init__(self, api_key=None, model=None):

        self.api_key = api_key or os.getenv("GEMINI_API_KEY")

        self.model = (
            model
            or os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        )

        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing. "
                "Please configure your .env file."
            )

        self.client = genai.Client(api_key=self.api_key)

        self.database_path = (
            Path(__file__).resolve().parent.parent
            / "database"
            / "business_sales.db"
        )

        if not self.database_path.exists():
            raise FileNotFoundError(
                "Business sales database not found."
            )

        self.max_retries = 4
        self.retry_delays = [2, 4, 8]

    # ==========================================
    # GEMINI AUTOMATIC RETRY SYSTEM
    # ==========================================

    def generate_content_with_retry(self, prompt):
        """
        Retry temporary Gemini API errors.
        Handles 429, 500, 502, 503 and 504.
        """

        retryable_status_codes = {
            429, 500, 502, 503, 504
        }

        for attempt in range(self.max_retries):

            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )

                if not response.text:
                    raise ValueError(
                        "Gemini returned an empty response."
                    )

                return response

            except errors.APIError as error:

                status_code = (
                    getattr(error, "code", None)
                    or getattr(error, "status_code", None)
                )

                if (
                    status_code not in retryable_status_codes
                    or attempt == self.max_retries - 1
                ):
                    raise

                delay = self.retry_delays[attempt]

                print(
                    f"Gemini API Error {status_code}. "
                    f"Retrying in {delay} seconds... "
                    f"Attempt {attempt + 1}/{self.max_retries}"
                )

                time.sleep(delay)

    # ==========================================
    # CURRENCY FORMATTING
    # ==========================================

    @staticmethod
    def format_indian_number(number):
        """Format numbers using Indian numbering system."""

        number = float(number)
        integer_part = int(number)
        decimal_part = f"{abs(number):.2f}".split(".")[1]

        is_negative = integer_part < 0
        integer_text = str(abs(integer_part))

        if len(integer_text) > 3:
            last_three = integer_text[-3:]
            remaining = integer_text[:-3]

            groups = []

            while len(remaining) > 2:
                groups.insert(0, remaining[-2:])
                remaining = remaining[:-2]

            if remaining:
                groups.insert(0, remaining)

            integer_text = ",".join(groups) + "," + last_three

        sign = "-" if is_negative else ""

        return f"{sign}{integer_text}.{decimal_part}"

    @classmethod
    def format_currency(cls, amount):
        """Format currency in Indian Rupees."""

        return f"₹{cls.format_indian_number(amount)}"

    @classmethod
    def enforce_inr_format(cls, text):
        """Convert USD currency formatting into Indian Rupees."""

        def replace_million(match):
            value = float(match.group(1).replace(",", ""))
            rupees = value * 1_000_000

            return cls.format_currency(rupees)

        def replace_billion(match):
            value = float(match.group(1).replace(",", ""))
            rupees = value * 1_000_000_000

            return cls.format_currency(rupees)

        text = re.sub(
            r"\$([\d,]+(?:\.\d+)?)\s*million",
            replace_million,
            text,
            flags=re.IGNORECASE
        )

        text = re.sub(
            r"\$([\d,]+(?:\.\d+)?)\s*billion",
            replace_billion,
            text,
            flags=re.IGNORECASE
        )

        def replace_amount(match):
            value = float(match.group(1).replace(",", ""))

            return cls.format_currency(value)

        text = re.sub(
            r"\$([\d,]+(?:\.\d+)?)",
            replace_amount,
            text
        )

        return text

    # ==========================================
    # DATABASE SCHEMA
    # ==========================================

    def get_database_schema(self) -> str:
        """Retrieve database table structure."""

        connection = sqlite3.connect(
            f"file:{self.database_path}?mode=ro",
            uri=True
        )

        try:
            cursor = connection.cursor()

            cursor.execute(
                "PRAGMA table_info(sales_transactions)"
            )

            columns = cursor.fetchall()

            schema = "\n".join(
                f"{column[1]} ({column[2]})"
                for column in columns
            )

            return (
                "Table: sales_transactions\n"
                f"Columns:\n{schema}"
            )

        finally:
            connection.close()

    # ==========================================
    # NATURAL LANGUAGE TO SQL
    # ==========================================

    def generate_sql(self, question: str) -> str:
        """Generate SQL from a natural language question."""

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Please enter a valid question.")

        schema = self.get_database_schema()

        prompt = f"""
You are an expert SQLite data analyst.

Your task is to convert the user's question into
a valid SQLite SELECT query.

DATABASE SCHEMA:
{schema}

STRICT RULES:
1. Generate only SELECT or WITH queries.
2. Never generate INSERT, UPDATE, DELETE or DROP.
3. Use only the sales_transactions table.
4. Use only the columns provided in the schema.
5. Do not generate multiple SQL statements.
6. Do not include markdown or explanations.
7. Return only the SQL query.

USER QUESTION:
{question}
"""

        response = self.generate_content_with_retry(prompt)

        sql_query = response.text.strip()

        sql_query = re.sub(
            r"^```(?:sql)?\s*|\s*```$",
            "",
            sql_query,
            flags=re.IGNORECASE
        ).strip()

        is_valid, message = SQLValidator.validate(sql_query)

        if not is_valid:
            raise ValueError(
                f"Generated SQL rejected: {message}"
            )

        return sql_query

    # ==========================================
    # SAFE SQL EXECUTION
    # ==========================================

    def execute_sql(self, sql_query: str):
        """Execute validated SQL using read-only access."""

        return SQLValidator.execute_safe_query(
            str(self.database_path),
            sql_query
        )

    # ==========================================
    # BUSINESS INSIGHTS
    # ==========================================

    def generate_insights(
        self,
        question: str,
        sql_query: str,
        results
    ) -> str:
        """Generate business insights using Indian currency."""

        prompt = f"""
You are QueryGenius AI, an intelligent business data analyst.

USER QUESTION:
{question}

SQL QUERY:
{sql_query}

DATABASE RESULTS:
{json.dumps(results, default=str)}

IMPORTANT CURRENCY RULES:
1. All financial values are in Indian Rupees (INR).
2. ALWAYS use ₹ symbol.
3. NEVER use $, USD or US Dollar.
4. Use Indian numbering format.
5. Example: ₹3,13,22,530.00
6. Avoid million/billion shorthand. Show exact amounts.

INSTRUCTIONS:
1. Answer the user's question clearly.
2. Explain important business findings.
3. Mention relevant numbers and trends.
4. Never invent data.
5. If no records are found, clearly mention that.
6. Keep the response professional and concise.
"""

        response = self.generate_content_with_retry(prompt)

        insights = response.text.strip()

        return self.enforce_inr_format(insights)

    # ==========================================
    # COMPLETE AI WORKFLOW
    # ==========================================

    def ask(self, question: str) -> Dict[str, Any]:
        """
        Complete AI workflow:
        Question → SQL → Validation → Database → Insights.
        """

        sql_query = self.generate_sql(question)

        results = self.execute_sql(sql_query)

        insights = self.generate_insights(
            question,
            sql_query,
            results
        )

        return {
            "success": True,
            "question": question,
            "sql_query": sql_query,
            "results": results,
            "total_records": len(results),
            "insights": insights
        }