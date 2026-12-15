import re
import sqlite3
from typing import Tuple


class SQLValidator:
    """
    Validates SQL queries and allows only safe SELECT statements.
    """

    BLOCKED_KEYWORDS = {
        "INSERT",
        "UPDATE",
        "DELETE",
        "DROP",
        "ALTER",
        "CREATE",
        "REPLACE",
        "TRUNCATE",
        "ATTACH",
        "DETACH",
        "PRAGMA",
        "VACUUM",
        "REINDEX",
        "GRANT",
        "REVOKE",
    }

    ALLOWED_START = ("SELECT", "WITH")

    @classmethod
    def validate(cls, query: str) -> Tuple[bool, str]:
        if not isinstance(query, str) or not query.strip():
            return False, "Query cannot be empty."

        sql = query.strip()

        # Remove SQL comments.
        sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
        sql = re.sub(r"--.*?$", " ", sql, flags=re.MULTILINE)

        if not sql.strip():
            return False, "Query cannot contain only comments."

        # Allow at most one trailing semicolon.
        sql = sql.strip()
        if ";" in sql.rstrip(";"):
            return False, "Multiple SQL statements are not allowed."

        sql = sql.rstrip(";").strip()

        if not re.match(r"^(SELECT|WITH)\b", sql, flags=re.IGNORECASE):
            return False, "Only SELECT queries are allowed."

        # Block dangerous SQL keywords.
        tokens = re.findall(r"\b[A-Za-z_]+\b", sql.upper())

        for keyword in tokens:
            if keyword in cls.BLOCKED_KEYWORDS:
                return False, f"Blocked SQL keyword: {keyword}"

        # Block SQLite extension and file-access functions.
        dangerous_functions = {
            "LOAD_EXTENSION",
            "WRITEFILE",
            "READFILE",
        }

        for function in dangerous_functions:
            if re.search(rf"\b{function}\s*\(", sql, flags=re.IGNORECASE):
                return False, f"Blocked SQL function: {function}"

        return True, "Query validated successfully."

    @classmethod
    def execute_safe_query(cls, database_path: str, query: str):
        """
        Executes a validated SELECT query using a read-only connection.
        """

        is_valid, message = cls.validate(query)

        if not is_valid:
            raise ValueError(message)

        database_uri = f"file:{database_path}?mode=ro"

        connection = sqlite3.connect(
            database_uri,
            uri=True
        )

        try:
            connection.set_authorizer(cls._read_only_authorizer)

            cursor = connection.cursor()
            cursor.execute(query)

            return cursor.fetchall()

        finally:
            connection.close()

    @staticmethod
    def _read_only_authorizer(action, arg1, arg2, database_name, trigger_name):
        """
        SQLite-level protection against database modifications.
        """

        allowed_actions = {
            sqlite3.SQLITE_SELECT,
            sqlite3.SQLITE_READ,
            sqlite3.SQLITE_FUNCTION,
        }

        if action in allowed_actions:
            return sqlite3.SQLITE_OK

        return sqlite3.SQLITE_DENY