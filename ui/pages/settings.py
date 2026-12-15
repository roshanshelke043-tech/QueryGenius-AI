import os
import sys
import sqlite3
import platform

from pathlib import Path
from datetime import datetime
from importlib.metadata import version, PackageNotFoundError

import streamlit as st


# ==========================================
# CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "database" / "business_sales.db"

APP_NAME = "QueryGenius AI"
APP_VERSION = "1.0.0"


# ==========================================
# PACKAGE VERSION
# ==========================================

def get_package_version(package_name):

    try:
        return version(package_name)

    except PackageNotFoundError:
        return "Not Installed"


# ==========================================
# DATABASE INFORMATION
# ==========================================

def get_database_information():

    information = {
        "connected": False,
        "records": 0,
        "columns": 0,
        "table": "sales_transactions",
        "size": 0,
        "error": None
    }

    if not DB_PATH.exists():
        information["error"] = "Database file not found."
        return information

    try:

        with sqlite3.connect(DB_PATH) as connection:

            cursor = connection.cursor()

            cursor.execute(
                "SELECT COUNT(*) FROM sales_transactions"
            )

            information["records"] = cursor.fetchone()[0]

            cursor.execute(
                "PRAGMA table_info(sales_transactions)"
            )

            information["columns"] = len(cursor.fetchall())

            information["connected"] = True

            information["size"] = DB_PATH.stat().st_size

    except sqlite3.Error as error:

        information["error"] = str(error)

    return information


# ==========================================
# MAIN SETTINGS PAGE
# ==========================================

def render_settings():

    st.markdown("## ⚙️ Settings")

    st.markdown(
        '<div style="color:#94A3B8;">'
        'Manage application configuration, AI integration, '
        'database and system information.'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    # ======================================
    # APPLICATION SETTINGS
    # ======================================

    st.markdown("### 🖥️ Application Settings")

    app_col1, app_col2, app_col3 = st.columns(3)

    with app_col1:

        st.metric(
            "Application Name",
            APP_NAME
        )

    with app_col2:

        st.metric(
            "Application Version",
            APP_VERSION
        )

    with app_col3:

        theme = st.get_option("theme.base") or "dark"

        st.metric(
            "Application Theme",
            theme.capitalize()
        )

    st.info(
        "The application currently uses the approved "
        "Dark Navy and Cyan interface."
    )

    st.markdown("---")

    # ======================================
    # AI MODEL SETTINGS
    # ======================================

    st.markdown("### 🤖 AI Model Settings")

    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    model_name = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )

    ai_col1, ai_col2 = st.columns(2)

    with ai_col1:

        st.markdown("**AI Provider**")

        st.markdown("Google Gemini")

        st.markdown("**Selected AI Model**")

        st.code(model_name)

    with ai_col2:

        st.markdown("**API Configuration Status**")

        if api_key:

            st.success("API Key Configured")

        else:

            st.error("API Key Not Configured")

        st.caption(
            "For security reasons, the actual API key "
            "is never displayed."
        )

    st.markdown("---")

    # ======================================
    # DATABASE INFORMATION
    # ======================================

    st.markdown("### 🗄️ Database Information")

    db_info = get_database_information()

    db_col1, db_col2, db_col3, db_col4 = st.columns(4)

    with db_col1:

        if db_info["connected"]:

            st.success("Connected")

        else:

            st.error("Disconnected")

        st.caption("Database Status")

    with db_col2:

        st.metric(
            "Total Records",
            f"{db_info['records']:,}"
        )

    with db_col3:

        st.metric(
            "Total Columns",
            db_info["columns"]
        )

    with db_col4:

        st.metric(
            "Database Size",
            f"{db_info['size'] / 1024:.2f} KB"
        )

    st.markdown("**Database Details**")

    database_details = {
        "Database Type": "SQLite",
        "Database File": "business_sales.db",
        "Database Table": db_info["table"],
        "Database Location": str(DB_PATH)
    }

    st.json(database_details)

    if db_info["error"]:

        st.error(db_info["error"])

    st.markdown("---")

    # ======================================
    # DATABASE SCHEMA
    # ======================================

    st.markdown("### 📋 Database Schema")

    if db_info["connected"]:

        try:

            with sqlite3.connect(DB_PATH) as connection:

                cursor = connection.cursor()

                cursor.execute(
                    "PRAGMA table_info(sales_transactions)"
                )

                schema = cursor.fetchall()

            schema_rows = []

            for column in schema:

                schema_rows.append({
                    "Column Name": column[1],
                    "Data Type": column[2],
                    "Primary Key": "Yes" if column[5] else "No"
                })

            st.dataframe(
                schema_rows,
                width="stretch",
                hide_index=True
            )

        except sqlite3.Error as error:

            st.error(f"Schema Error: {error}")

    st.markdown("---")

    # ======================================
    # SYSTEM INFORMATION
    # ======================================

    st.markdown("### 💻 System Information")

    system_col1, system_col2 = st.columns(2)

    with system_col1:

        st.markdown("**Python Version**")

        st.code(platform.python_version())

        st.markdown("**Operating System**")

        st.code(platform.system())

        st.markdown("**Platform Architecture**")

        st.code(platform.machine())

    with system_col2:

        st.markdown("**Streamlit Version**")

        st.code(get_package_version("streamlit"))

        st.markdown("**Pandas Version**")

        st.code(get_package_version("pandas"))

        st.markdown("**Plotly Version**")

        st.code(get_package_version("plotly"))

        st.markdown("**NumPy Version**")

        st.code(get_package_version("numpy"))

    st.markdown("---")

    # ======================================
    # PROJECT INFORMATION
    # ======================================

    st.markdown("### 🚀 Project Information")

    project_details = [
        ("Project Name", "QueryGenius AI"),
        ("Project Type", "Intelligent Data Analytics Platform"),
        ("Programming Language", "Python"),
        ("Frontend Framework", "Streamlit"),
        ("Database", "SQLite"),
        ("Data Processing", "Pandas, NumPy"),
        ("Data Visualization", "Plotly"),
        ("AI Integration", "Google Gemini API"),
        ("Report Generation", "ReportLab"),
        ("Export Formats", "CSV, Excel, PDF")
    ]

    project_df = []

    for label, value in project_details:

        project_df.append({
            "Component": label,
            "Technology / Details": value
        })

    st.dataframe(
        project_df,
        width="stretch",
        hide_index=True
    )

    st.markdown("---")

    # ======================================
    # SYSTEM STATUS
    # ======================================

    st.markdown("### 🟢 System Status")

    status_col1, status_col2, status_col3 = st.columns(3)

    with status_col1:

        st.success("Application Running")

    with status_col2:

        if db_info["connected"]:
            st.success("Database Operational")
        else:
            st.error("Database Error")

    with status_col3:

        if api_key:
            st.success("AI Configuration Ready")
        else:
            st.warning("AI Configuration Missing")

    st.markdown("---")

    st.caption(
        f"QueryGenius AI v{APP_VERSION} | "
        f"Last Updated: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}"
    )

    st.caption(
        "Powered by Python, Streamlit, SQLite and Google Gemini AI."
    )