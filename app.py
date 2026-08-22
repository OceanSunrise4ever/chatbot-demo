from __future__ import annotations

import json
import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# Ensure synthetic demo database exists before running database calls
from create_demo_database import DB_PATH, create_demo_database

if not os.path.exists(DB_PATH):
    create_demo_database(DB_PATH)

from database import (
    DatabaseError,
    get_database_path,
    get_database_schema,
    get_table_names,
    get_table_preview,
    run_select_query,
    validate_select_query,
)

load_dotenv()


st.set_page_config(
    page_title="MICS Synthetic SQLite Chatbot",
    page_icon="💬",
    layout="wide",
)

st.title("MICS Database Chatbot")

# Explicit notice regarding synthetic data for competition reviewers
st.warning(
    "⚠️ **Competition Demo Notice:** This application is running in demonstration mode using "
    "a **100% fictional synthetic database** (`data/demo.db`). It contains **no real personal information**."
)

st.caption(
    "Ask questions about synthetic researchers, organizations, projects, events, and partnerships."
)


def get_openai_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY is missing from the .env file."
        )

    return OpenAI(api_key=api_key)


def get_model_name() -> str:
    return os.getenv(
        "OPENAI_MODEL",
        "gpt-5-mini",
    )


@st.cache_data(ttl=300)
def load_schema() -> str:
    return get_database_schema()


@st.cache_data(ttl=300)
def load_tables() -> list[str]:
    return get_table_names()


def generate_sql(
    question: str,
    schema: str,
) -> dict:
    client = get_openai_client()

    instructions = """
You are a SQLite query-generation assistant.

Convert the user's question into one safe SQLite SELECT query.

Important database rules:

1. Use only the tables and columns included in the supplied schema.
2. Do not invent table names or column names.
3. Generate only SELECT statements or WITH statements ending in SELECT.
4. Never generate INSERT, UPDATE, DELETE, DROP, ALTER, CREATE,
   REPLACE, ATTACH, DETACH, VACUUM, PRAGMA or TRIGGER statements.
5. Table and column names may contain spaces, periods, hyphens
   and special characters.
6. Always surround table and column names with double quotes.
7. Use SQLite syntax.
8. Add LIMIT 200 unless the query returns an aggregate result.
9. Use case-insensitive text searches where appropriate.
10. Return only valid JSON, without markdown.

Return:

{
  "can_answer": true,
  "sql": "SELECT ...",
  "explanation": "Briefly explain the query",
  "reason": ""
}

If the schema does not contain enough information, return:

{
  "can_answer": false,
  "sql": "",
  "explanation": "",
  "reason": "Explain why the question cannot be answered"
}
"""

    prompt = f"""
DATABASE SCHEMA
===============
{schema}

USER QUESTION
=============
{question}
"""

    response = client.responses.create(
        model=get_model_name(),
        instructions=instructions,
        input=prompt,
    )

    response_text = response.output_text.strip()

    response_text = (
        response_text
        .removeprefix("```json")
        .removesuffix("```")
        .strip()
    )

    return json.loads(response_text)


def dataframe_to_json(
    dataframe: pd.DataFrame,
    maximum_rows: int = 50,
) -> str:
    limited_dataframe = dataframe.head(maximum_rows).copy()

    for column in limited_dataframe.columns:
        limited_dataframe[column] = (
            limited_dataframe[column]
            .astype(object)
            .where(
                pd.notna(limited_dataframe[column]),
                None,
            )
        )

    return json.dumps(
        {
            "total_rows_returned": len(dataframe),
            "rows_sent_to_model": len(limited_dataframe),
            "columns": list(limited_dataframe.columns),
            "records": limited_dataframe.to_dict(
                orient="records"
            ),
        },
        default=str,
        ensure_ascii=False,
    )


def generate_answer(
    question: str,
    sql: str,
    dataframe: pd.DataFrame,
) -> str:
    client = get_openai_client()

    instructions = """
You are an assistant analyzing SQLite query results.

Answer the user's question using only the supplied query results.

Rules:

1. Do not invent names, phone numbers, email addresses,
   organizations or totals.
2. State clearly when no records were found.
3. Keep the answer easy to understand.
4. Mention the number of matching records when helpful.
5. Do not expose unnecessary personal information.
6. Do not claim that limited query results represent the
   complete database unless the SQL confirms this.
"""

    prompt = f"""
USER QUESTION
=============
{question}

EXECUTED SQL
============
{sql}

QUERY RESULT
============
{dataframe_to_json(dataframe)}
"""

    response = client.responses.create(
        model=get_model_name(),
        instructions=instructions,
        input=prompt,
    )

    return response.output_text.strip()


if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello. Ask me a question about the synthetic "
                "demo database."
            ),
        }
    ]


with st.sidebar:
    st.header("Database connection")

    try:
        database_path = get_database_path()
        tables = load_tables()

        st.success("Synthetic database connected")

        st.code(str(database_path))

        st.write(f"Tables available: **{len(tables)}**")

        if tables:
            selected_table = st.selectbox(
                "Select a table",
                tables,
            )

            preview_limit = st.slider(
                "Preview rows",
                min_value=5,
                max_value=50,
                value=10,
                step=5,
            )

            if st.button("Preview selected table"):
                preview_dataframe = get_table_preview(
                    selected_table,
                    preview_limit,
                )

                st.dataframe(
                    preview_dataframe,
                    use_container_width=True,
                    hide_index=True,
                )

        with st.expander("View database schema"):
            st.code(
                load_schema(),
                language="text",
            )

    except DatabaseError as exc:
        st.error(str(exc))
        st.stop()

    st.divider()

    show_sql = st.toggle(
        "Show generated SQL",
        value=True,
    )

    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("sql") and show_sql:
            with st.expander("Generated SQL"):
                st.code(
                    message["sql"],
                    language="sql",
                )

        if message.get("data") is not None:
            st.dataframe(
                message["data"],
                use_container_width=True,
                hide_index=True,
            )


question = st.chat_input(
    "Example: Which projects are led by researchers in Verdant City?"
)


if question:
    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching the database..."):
                schema = load_schema()

                sql_result = generate_sql(
                    question,
                    schema,
                )

                if not sql_result.get("can_answer"):
                    answer = (
                        "I cannot answer this question from the "
                        "available database. "
                        + sql_result.get(
                            "reason",
                            "Required data is unavailable.",
                        )
                    )

                    st.warning(answer)

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                        }
                    )

                else:
                    safe_sql = validate_select_query(
                        sql_result["sql"]
                    )

                    if show_sql:
                        with st.expander(
                            "Generated SQL",
                            expanded=True,
                        ):
                            st.code(
                                safe_sql,
                                language="sql",
                            )

                            st.caption(
                                sql_result.get(
                                    "explanation",
                                    "",
                                )
                            )

                    result_dataframe = run_select_query(
                        safe_sql
                    )

                    answer = generate_answer(
                        question,
                        safe_sql,
                        result_dataframe,
                    )

                    st.markdown(answer)

                    if result_dataframe.empty:
                        st.info(
                            "No matching records were found."
                        )
                    else:
                        st.dataframe(
                            result_dataframe,
                            use_container_width=True,
                            hide_index=True,
                        )

                        csv_data = result_dataframe.to_csv(
                            index=False
                        ).encode("utf-8")

                        st.download_button(
                            "Download results as CSV",
                            data=csv_data,
                            file_name="mics_query_results.csv",
                            mime="text/csv",
                        )

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "sql": safe_sql,
                            "data": result_dataframe,
                        }
                    )

        except json.JSONDecodeError:
            error_message = (
                "The GPT model returned an invalid response. "
                "Please ask the question again."
            )
            st.error(error_message)

        except DatabaseError as exc:
            error_message = f"Database error: {exc}"
            st.error(error_message)

        except Exception as exc:
            error_message = f"Application error: {exc}"
            st.error(error_message)
