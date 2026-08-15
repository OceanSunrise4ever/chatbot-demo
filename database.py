from __future__ import annotations

import os
import re
import sqlite3
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

load_dotenv()


class DatabaseError(Exception):
    """Database-related application error."""


def get_database_path() -> Path:
    database_path = os.getenv("SQLITE_DB_PATH", "data/test.db")
    resolved_path = Path(database_path).expanduser().resolve()

    if not resolved_path.exists():
        raise DatabaseError(
            f"Database file was not found at:\n{resolved_path}"
        )

    return resolved_path


def get_connection() -> sqlite3.Connection:
    """
    Open the SQLite database in read-only mode.
    """
    database_path = get_database_path()

    database_uri = f"file:{database_path.as_posix()}?mode=ro"

    try:
        connection = sqlite3.connect(
            database_uri,
            uri=True,
            check_same_thread=False,
            timeout=30,
        )

        connection.row_factory = sqlite3.Row
        return connection

    except sqlite3.Error as exc:
        raise DatabaseError(
            f"Unable to connect to the SQLite database: {exc}"
        ) from exc


def quote_identifier(identifier: str) -> str:
    """
    Safely quote SQLite table or column names.

    This is important because your tables and columns contain spaces,
    periods and hyphens.
    """
    return '"' + identifier.replace('"', '""') + '"'


def get_table_names() -> list[str]:
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        )

        return [row["name"] for row in cursor.fetchall()]

    except sqlite3.Error as exc:
        raise DatabaseError(
            f"Unable to read table names: {exc}"
        ) from exc

    finally:
        connection.close()


def get_database_schema() -> str:
    """
    Return all tables and columns in a format GPT can understand.
    """
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        )

        tables = cursor.fetchall()
        schema_parts: list[str] = []

        for table_row in tables:
            table_name = table_row["name"]
            quoted_table = quote_identifier(table_name)

            cursor.execute(f"PRAGMA table_info({quoted_table})")
            columns = cursor.fetchall()

            column_descriptions = []

            for column in columns:
                column_name = column["name"]
                column_type = column["type"] or "TEXT"

                details = f'- "{column_name}" {column_type}'

                if column["pk"]:
                    details += " PRIMARY KEY"

                column_descriptions.append(details)

            schema_parts.append(
                f'Table: "{table_name}"\n'
                + "\n".join(column_descriptions)
            )

        if not schema_parts:
            return "No user-created tables were found."

        return "\n\n".join(schema_parts)

    except sqlite3.Error as exc:
        raise DatabaseError(
            f"Unable to read database schema: {exc}"
        ) from exc

    finally:
        connection.close()


def get_table_preview(
    table_name: str,
    limit: int = 10,
) -> pd.DataFrame:
    available_tables = get_table_names()

    if table_name not in available_tables:
        raise DatabaseError("Invalid table name.")

    limit = min(max(limit, 1), 100)
    quoted_table = quote_identifier(table_name)

    connection = get_connection()

    try:
        query = f"SELECT * FROM {quoted_table} LIMIT ?"

        return pd.read_sql_query(
            query,
            connection,
            params=(limit,),
        )

    except Exception as exc:
        raise DatabaseError(
            f"Unable to preview table: {exc}"
        ) from exc

    finally:
        connection.close()


def clean_generated_sql(sql: str) -> str:
    sql = sql.strip()

    sql = re.sub(
        r"^```(?:sql)?\s*",
        "",
        sql,
        flags=re.IGNORECASE,
    )

    sql = re.sub(
        r"\s*```$",
        "",
        sql,
    )

    return sql.strip().rstrip(";")


def validate_select_query(sql: str) -> str:
    """
    Allow only one read-only SELECT query.
    """
    cleaned_sql = clean_generated_sql(sql)

    if not cleaned_sql:
        raise DatabaseError("GPT generated an empty SQL query.")

    # Prevent multiple statements.
    if ";" in cleaned_sql:
        raise DatabaseError(
            "Multiple SQL statements are not allowed."
        )

    normalized_sql = re.sub(
        r"\s+",
        " ",
        cleaned_sql,
    ).upper()

    if not (
        normalized_sql.startswith("SELECT ")
        or normalized_sql.startswith("WITH ")
    ):
        raise DatabaseError(
            "Only SELECT queries are allowed."
        )

    prohibited_words = [
        "INSERT",
        "UPDATE",
        "DELETE",
        "DROP",
        "ALTER",
        "CREATE",
        "REPLACE",
        "ATTACH",
        "DETACH",
        "VACUUM",
        "PRAGMA",
        "TRIGGER",
    ]

    for word in prohibited_words:
        if re.search(rf"\b{word}\b", normalized_sql):
            raise DatabaseError(
                f"Prohibited SQL operation detected: {word}"
            )

    if " LIMIT " not in f" {normalized_sql} ":
        cleaned_sql += "\nLIMIT 200"

    return cleaned_sql


def run_select_query(sql: str) -> pd.DataFrame:
    safe_sql = validate_select_query(sql)
    connection = get_connection()

    try:
        return pd.read_sql_query(
            safe_sql,
            connection,
        )

    except Exception as exc:
        raise DatabaseError(
            f"SQL query failed: {exc}"
        ) from exc

    finally:
        connection.close()
