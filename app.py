from dotenv import load_dotenv
load_dotenv()

import sqlite3
import streamlit as st
import pandas as pd
import plotly.express as px

from pathlib import Path
from ui.pages.data_upload import render_data_upload
from ui.pages.data_analytics import render_data_analytics
from ui.pages.data_management import render_data_management
from ui.pages.ai_assistant import render_ai_assistant
from ui.pages.reports import render_reports
from ui.pages.settings import render_settings
from core.ai_engine import AIEngine


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="QueryGenius AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_PATH = Path(__file__).parent / "database" / "business_sales.db"


# ==========================================
# AI ENGINE INITIALIZATION
# ==========================================

@st.cache_resource
def get_dashboard_ai_engine():
    return AIEngine()


def get_dashboard_result_columns(sql_query):

    ai = get_dashboard_ai_engine()

    connection = sqlite3.connect(
        f"file:{ai.database_path}?mode=ro",
        uri=True
    )

    try:
        cursor = connection.cursor()
        cursor.execute(sql_query)

        return [
            description[0]
            for description in cursor.description
        ]

    finally:
        connection.close()


def process_dashboard_question(question):

    try:

        with st.spinner("🤖 Gemini AI is analyzing your data..."):

            ai = get_dashboard_ai_engine()

            response = ai.ask(question)

            return {
                "success": True,
                "question": question,
                "insights": response["insights"],
                "sql_query": response["sql_query"],
                "results": response["results"],
                "total_records": response["total_records"]
            }

    except Exception as error:

        return {
            "success": False,
            "question": question,
            "error": str(error)
        }


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #0A0F1C;
    color: #F8FAFC;
}

[data-testid="stSidebar"] {
    background-color: #0D1423;
    border-right: 1px solid #1E293B;
}

[data-testid="stSidebar"] * {
    color: #F8FAFC;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

.main-title {
    font-size: 29px;
    font-weight: 800;
    color: #F8FAFC;
}

.subtitle {
    color: #94A3B8;
    font-size: 13px;
}

.section-title {
    font-size: 17px;
    font-weight: 700;
    color: #F8FAFC;
    margin-bottom: 12px;
}

.kpi-card {
    background: linear-gradient(145deg, #151F32, #111827);
    border: 1px solid #243247;
    border-radius: 13px;
    padding: 19px;
    min-height: 125px;
}

.kpi-label {
    color: #94A3B8;
    font-size: 13px;
}

.kpi-value {
    color: #F8FAFC;
    font-size: clamp(16px, 1.5vw, 22px);
    font-weight: 800;
    margin-top: 10px;
    white-space: nowrap;
}

.kpi-icon {
    font-size: 20px;
}

.panel {
    background-color: #111827;
    border: 1px solid #243247;
    border-radius: 13px;
    padding: 16px;
}

.brand {
    font-size: 23px;
    font-weight: 800;
    color: #00E5FF;
}

.brand-sub {
    color: #64748B;
    font-size: 11px;
    letter-spacing: 2px;
}

div[data-testid="stMetric"] {
    background: #111827;
    border: 1px solid #243247;
    padding: 15px;
    border-radius: 12px;
}

.stButton button {
    background-color: #00BCD4;
    color: #06111D;
    border: none;
    border-radius: 8px;
    font-weight: 700;
}

.stButton button:hover {
    background-color: #00E5FF;
    color: #06111D;
}

hr {
    border-color: #243247;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# DATABASE CONNECTION
# ==========================================

@st.cache_data(ttl=60)
def load_data():

    if not DB_PATH.exists():
        return pd.DataFrame()

    try:

        connection = sqlite3.connect(DB_PATH)

        df = pd.read_sql_query(
            "SELECT * FROM sales_transactions",
            connection
        )

        connection.close()

        if "transaction_date" in df.columns:

            df["transaction_date"] = pd.to_datetime(
                df["transaction_date"],
                errors="coerce"
            )

        return df

    except Exception as error:

        st.error(f"Database Error: {error}")

        return pd.DataFrame()


df = load_data()


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown(
        '<div class="brand">⚡ QueryGenius AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="brand-sub">INTELLIGENT ANALYTICS</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.markdown("### MAIN MENU")

    navigation = [
        "Dashboard",
        "Data Upload",
        "Data Analytics",
        "Data Management",
        "AI Data Assistant",
        "Reports & Export",
        "Settings"
    ]

    selected_page = st.radio(
        "Navigation",
        navigation,
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.markdown("### DATABASE STATUS")

    if not df.empty:

        st.success("Database Connected")

        st.caption(
            f"{len(df):,} Records Available"
        )

    else:

        st.error("Database Not Available")

    st.markdown("---")

    st.caption("QueryGenius AI v1.0")
    st.caption("Powered by Python & Gemini AI")


# ==========================================
# HEADER
# ==========================================

header_col1, header_col2 = st.columns([4, 1])

with header_col1:

    st.markdown(
        '<div class="main-title">QueryGenius AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Intelligent Data Analytics Platform'
        '</div>',
        unsafe_allow_html=True
    )

with header_col2:

    st.markdown("### 👤 Admin")
    st.caption("Administrator")


st.markdown("---")


# ==========================================
# DASHBOARD
# ==========================================

if selected_page == "Dashboard":

    if df.empty:

        st.warning(
            "Sales database is empty or unavailable. "
            "Please check database/business_sales.db."
        )

        st.stop()

    main_col, assistant_col = st.columns(
        [3.2, 1.1],
        gap="large"
    )

    with main_col:

        st.markdown("### 📊 Dashboard Overview")

        revenue = df["total_amount"].sum()

        orders = len(df)

        customers = df["customer_id"].nunique()

        avg_order = revenue / orders if orders else 0

        kpi1, kpi2, kpi3, kpi4 = st.columns(4)

        kpis = [
            (kpi1, "💰", "Total Revenue", f"₹{revenue:,.0f}"),
            (kpi2, "🛒", "Total Orders", f"{orders:,}"),
            (kpi3, "👥", "Total Customers", f"{customers:,}"),
            (kpi4, "📈", "Average Order", f"₹{avg_order:,.0f}")
        ]

        for col, icon, label, value in kpis:

            with col:

                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-icon">{icon}</div>
                    <div class="kpi-label">{label}</div>
                    <div class="kpi-value">{value}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        chart1, chart2 = st.columns(2, gap="medium")

        with chart1:

            st.markdown(
                '<div class="section-title">Monthly Sales Trend</div>',
                unsafe_allow_html=True
            )

            monthly = df.dropna(
                subset=["transaction_date"]
            ).copy()

            monthly["Month"] = (
                monthly["transaction_date"]
                .dt.to_period("M")
                .astype(str)
            )

            monthly_sales = (
                monthly.groupby("Month")["total_amount"]
                .sum()
                .reset_index()
                .sort_values("Month")
                .tail(12)
            )

            fig = px.area(
                monthly_sales,
                x="Month",
                y="total_amount"
            )

            fig.update_traces(
                line_color="#00E5FF",
                fillcolor="rgba(0,229,255,0.12)"
            )

            fig.update_layout(
                height=280,
                paper_bgcolor="#111827",
                plot_bgcolor="#111827",
                font_color="#CBD5E1",
                margin=dict(l=10, r=10, t=20, b=10),
                xaxis_title=None,
                yaxis_title=None
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

        with chart2:

            st.markdown(
                '<div class="section-title">Revenue by Category</div>',
                unsafe_allow_html=True
            )

            category_sales = (
                df.groupby("category")["total_amount"]
                .sum()
                .reset_index()
            )

            fig2 = px.pie(
                category_sales,
                names="category",
                values="total_amount",
                hole=0.65
            )

            fig2.update_layout(
                height=280,
                paper_bgcolor="#111827",
                plot_bgcolor="#111827",
                font_color="#CBD5E1",
                margin=dict(l=5, r=5, t=15, b=5),
                legend_title=None
            )

            fig2.update_traces(
                textposition="inside",
                textinfo="percent"
            )

            st.plotly_chart(
                fig2,
                width="stretch"
            )

        st.markdown(
            '<div class="section-title">Top Performing Products</div>',
            unsafe_allow_html=True
        )

        top_products = (
            df.groupby("product_name")["total_amount"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
            .reset_index()
        )

        st.dataframe(
            top_products,
            width="stretch",
            hide_index=True
        )

        st.markdown(
            '<div class="section-title">🧾 Recent Transactions</div>',
            unsafe_allow_html=True
        )

        recent = df.sort_values(
            "transaction_id",
            ascending=False
        ).head(7)

        display_columns = [
            "transaction_id",
            "customer_name",
            "product_name",
            "total_amount",
            "order_status"
        ]

        st.dataframe(
            recent[display_columns],
            width="stretch",
            hide_index=True
        )

    # ======================================
    # DASHBOARD AI ASSISTANT PANEL
    # ======================================

    with assistant_col:

        st.markdown(
            '<div class="section-title">🤖 AI Assistant</div>',
            unsafe_allow_html=True
        )

        with st.container(border=True):

            st.markdown("### Hello, Admin! 👋")

            st.caption(
                "Your intelligent data assistant is ready."
            )

            st.markdown("---")

            st.markdown("**Suggested Questions**")

            questions = [
                "What is my total revenue?",
                "Show top 5 products",
                "Which category performs best?",
                "Show total orders"
            ]

            if "dashboard_ai_input" not in st.session_state:
                st.session_state.dashboard_ai_input = ""

            if "dashboard_ai_response" not in st.session_state:
                st.session_state.dashboard_ai_response = None

            for index, question in enumerate(questions):

                if st.button(
                    question,
                    key=f"dashboard_question_{index}",
                    width="stretch"
                ):

                    st.session_state.dashboard_ai_input = question

            st.markdown("---")

            user_question = st.text_area(
                "Ask your data",
                key="dashboard_ai_input",
                placeholder="Ask anything about your sales data...",
                height=110
            )

            if st.button(
                "✨ Ask AI",
                key="dashboard_ask_ai",
                width="stretch"
            ):

                if user_question.strip():

                    response = process_dashboard_question(
                        user_question.strip()
                    )

                    st.session_state.dashboard_ai_response = response

                else:

                    st.warning("Please enter a question first.")

            # DISPLAY AI RESPONSE

            response = st.session_state.dashboard_ai_response

            if response:

                st.markdown("---")

                if response["success"]:

                    st.markdown("### 💡 AI Business Insights")

                    st.markdown(response["insights"])

                    st.markdown("---")

                    with st.expander("🔍 View Generated SQL"):

                        st.code(
                            response["sql_query"],
                            language="sql"
                        )

                    results = response["results"]

                    if results:

                        try:

                            columns = get_dashboard_result_columns(
                                response["sql_query"]
                            )

                            result_df = pd.DataFrame(
                                results,
                                columns=columns
                            )

                            st.markdown("### 📋 Query Results")

                            st.caption(
                                f"{len(result_df):,} records returned"
                            )

                            st.dataframe(
                                result_df,
                                width="stretch",
                                hide_index=True
                            )

                            csv_data = result_df.to_csv(
                                index=False
                            ).encode("utf-8-sig")

                            st.download_button(
                                "⬇️ Download CSV",
                                data=csv_data,
                                file_name="querygenius_dashboard_results.csv",
                                mime="text/csv",
                                key="dashboard_ai_download",
                                width="stretch"
                            )

                        except Exception as error:

                            st.warning(
                                f"Could not display query results: {error}"
                            )

                    else:

                        st.info("No records found for this question.")

                else:

                    st.error(
                        f"AI Assistant Error: {response['error']}"
                    )

            st.markdown("---")

            st.markdown("**💡 Quick Insights**")

            st.caption(
                f"📊 Your database contains {orders:,} transactions."
            )

            st.caption(
                f"💰 Total recorded revenue: ₹{revenue:,.0f}"
            )

            st.caption(
                f"👥 Total unique customers: {customers:,}"
            )


# ==========================================
# DATA UPLOAD
# ==========================================

elif selected_page == "Data Upload":

    render_data_upload()


# ==========================================
# DATA ANALYTICS
# ==========================================

elif selected_page == "Data Analytics":

    render_data_analytics()


# ==========================================
# DATA MANAGEMENT
# ==========================================

elif selected_page == "Data Management":

    render_data_management()


# ==========================================
# AI DATA ASSISTANT
# ==========================================

elif selected_page == "AI Data Assistant":

    render_ai_assistant()


# ==========================================
# REPORTS & EXPORT
# ==========================================

elif selected_page == "Reports & Export":

    render_reports()


# ==========================================
# SETTINGS
# ==========================================

elif selected_page == "Settings":

    render_settings()