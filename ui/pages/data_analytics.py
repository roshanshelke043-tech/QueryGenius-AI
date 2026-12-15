import sqlite3
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px


# ==========================================
# PAGE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "database" / "business_sales.db"


# ==========================================
# CUSTOM STYLING
# ==========================================

def apply_analytics_style():
    st.markdown(
        """
        <style>
        .analytics-title {
            color: #00E5FF;
            font-size: 30px;
            font-weight: 800;
            margin-bottom: 5px;
        }

        .analytics-subtitle {
            color: #9CA3AF;
            font-size: 14px;
            margin-bottom: 25px;
        }

        div[data-testid="stMetric"] {
            background: #111827;
            border: 1px solid #263449;
            padding: 18px;
            border-radius: 12px;
        }

        div[data-testid="stMetricLabel"] {
            color: #9CA3AF;
        }

        div[data-testid="stMetricValue"] {
            color: #00E5FF;
        }

        .section-title {
            color: #00E5FF;
            font-size: 19px;
            font-weight: 700;
            margin-top: 15px;
            margin-bottom: 12px;
        }
        </style>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# LOAD SALES DATA
# ==========================================

@st.cache_data(ttl=60)
def load_sales_data():

    if not DB_PATH.exists():
        return pd.DataFrame()

    try:
        connection = sqlite3.connect(DB_PATH)

        query = """
            SELECT *
            FROM sales_transactions
            ORDER BY transaction_date DESC
        """

        df = pd.read_sql_query(query, connection)
        connection.close()

        if df.empty:
            return df

        df["transaction_date"] = pd.to_datetime(
            df["transaction_date"],
            errors="coerce"
        )

        numeric_columns = [
            "age",
            "quantity",
            "unit_price",
            "discount",
            "total_amount"
        ]

        for column in numeric_columns:
            if column in df.columns:
                df[column] = pd.to_numeric(
                    df[column],
                    errors="coerce"
                ).fillna(0)

        return df

    except Exception as error:
        st.error(f"Database Error: {error}")
        return pd.DataFrame()


# ==========================================
# CURRENCY FORMAT
# ==========================================

def format_currency(value):

    try:
        return f"₹{float(value):,.2f}"
    except (ValueError, TypeError):
        return "₹0.00"


# ==========================================
# FILTER SALES DATA
# ==========================================

def apply_filters(df):

    if df.empty:
        return df

    st.markdown(
        '<div class="section-title">🔎 Data Filters</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    categories = sorted(
        df["category"].dropna().astype(str).unique().tolist()
    )

    regions = sorted(
        df["region"].dropna().astype(str).unique().tolist()
    )

    channels = sorted(
        df["sales_channel"].dropna().astype(str).unique().tolist()
    )

    with col1:
        selected_categories = st.multiselect(
            "Category",
            options=categories,
            default=[],
            placeholder="Select Category",
            key="analytics_category"
        )

    with col2:
        selected_regions = st.multiselect(
            "Region",
            options=regions,
            default=[],
            placeholder="Select Region",
            key="analytics_region"
        )

    with col3:
        selected_channels = st.multiselect(
            "Sales Channel",
            options=channels,
            default=[],
            placeholder="Select Sales Channel",
            key="analytics_channel"
        )

    filtered_df = df.copy()

    # Empty selection means ALL records.
    if selected_categories:
        filtered_df = filtered_df[
            filtered_df["category"].isin(selected_categories)
        ]

    if selected_regions:
        filtered_df = filtered_df[
            filtered_df["region"].isin(selected_regions)
        ]

    if selected_channels:
        filtered_df = filtered_df[
            filtered_df["sales_channel"].isin(selected_channels)
        ]

    # Date Filter
    if filtered_df.empty:
        st.info("No records available for the selected filters.")
        return filtered_df

    min_date = filtered_df["transaction_date"].min().date()
    max_date = filtered_df["transaction_date"].max().date()

    date_col1, date_col2 = st.columns(2)

    with date_col1:
        start_date = st.date_input(
            "Start Date",
            value=min_date,
            min_value=min_date,
            max_value=max_date,
            key="analytics_start_date"
        )

    with date_col2:
        end_date = st.date_input(
            "End Date",
            value=max_date,
            min_value=min_date,
            max_value=max_date,
            key="analytics_end_date"
        )

    if start_date > end_date:
        st.warning("Start Date cannot be after End Date.")
        return filtered_df.iloc[0:0]

    filtered_df = filtered_df[
        (filtered_df["transaction_date"].dt.date >= start_date)
        & (filtered_df["transaction_date"].dt.date <= end_date)
    ]

    return filtered_df


# ==========================================
# KPI CARDS
# ==========================================

def display_kpis(df):

    total_revenue = df["total_amount"].sum()
    total_orders = df["transaction_id"].nunique()
    total_customers = df["customer_id"].nunique()
    total_units = df["quantity"].sum()

    average_order_value = (
        total_revenue / total_orders
        if total_orders > 0 else 0
    )

    average_unit_price = (
        df["unit_price"].mean()
        if not df.empty else 0
    )

    st.markdown(
        '<div class="section-title">📊 Key Performance Indicators</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Revenue",
        format_currency(total_revenue)
    )

    col2.metric(
        "Total Orders",
        f"{total_orders:,}"
    )

    col3.metric(
        "Total Customers",
        f"{total_customers:,}"
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Average Order Value",
        format_currency(average_order_value)
    )

    col5.metric(
        "Total Units Sold",
        f"{total_units:,}"
    )

    col6.metric(
        "Average Unit Price",
        format_currency(average_unit_price)
    )


# ==========================================
# MONTHLY SALES TREND
# ==========================================

def display_monthly_sales(df):

    st.markdown(
        '<div class="section-title">📈 Monthly Sales Trend</div>',
        unsafe_allow_html=True
    )

    monthly_data = df.copy()

    monthly_data["Month"] = (
        monthly_data["transaction_date"].dt.to_period("M").astype(str)
    )

    monthly_sales = (
        monthly_data.groupby("Month", as_index=False)
        .agg(
            Revenue=("total_amount", "sum"),
            Orders=("transaction_id", "nunique")
        )
    )

    monthly_sales = monthly_sales.sort_values("Month")

    fig = px.line(
        monthly_sales,
        x="Month",
        y="Revenue",
        markers=True,
        title="Monthly Revenue Performance",
        template="plotly_dark"
    )

    fig.update_traces(
        line=dict(color="#00E5FF", width=3),
        marker=dict(size=8)
    )

    fig.update_layout(
        paper_bgcolor="#0A0F1C",
        plot_bgcolor="#111827",
        font_color="#FFFFFF",
        xaxis_title="Month",
        yaxis_title="Revenue (₹)",
        hovermode="x unified"
    )

    st.plotly_chart(fig, use_container_width=True)


# ==========================================
# CATEGORY REVENUE
# ==========================================

def display_category_chart(df):

    st.markdown(
        '<div class="section-title">🍩 Revenue by Category</div>',
        unsafe_allow_html=True
    )

    category_data = (
        df.groupby("category", as_index=False)
        .agg(Revenue=("total_amount", "sum"))
        .sort_values("Revenue", ascending=False)
    )

    fig = px.pie(
        category_data,
        names="category",
        values="Revenue",
        hole=0.55,
        title="Category Revenue Distribution",
        template="plotly_dark"
    )

    fig.update_layout(
        paper_bgcolor="#0A0F1C",
        font_color="#FFFFFF"
    )

    st.plotly_chart(fig, use_container_width=True)


# ==========================================
# REGION REVENUE
# ==========================================

def display_region_chart(df):

    st.markdown(
        '<div class="section-title">🌍 Revenue by Region</div>',
        unsafe_allow_html=True
    )

    region_data = (
        df.groupby("region", as_index=False)
        .agg(Revenue=("total_amount", "sum"))
        .sort_values("Revenue", ascending=True)
    )

    fig = px.bar(
        region_data,
        x="Revenue",
        y="region",
        orientation="h",
        title="Regional Revenue Performance",
        template="plotly_dark",
        text_auto=".2s"
    )

    fig.update_traces(
        marker_color="#00E5FF"
    )

    fig.update_layout(
        paper_bgcolor="#0A0F1C",
        plot_bgcolor="#111827",
        font_color="#FFFFFF",
        xaxis_title="Revenue (₹)",
        yaxis_title="Region"
    )

    st.plotly_chart(fig, use_container_width=True)


# ==========================================
# TOP PERFORMING PRODUCTS
# ==========================================

def display_top_products(df):

    st.markdown(
        '<div class="section-title">🏆 Top Performing Products</div>',
        unsafe_allow_html=True
    )

    products = (
        df.groupby("product_name", as_index=False)
        .agg(
            Revenue=("total_amount", "sum"),
            Units_Sold=("quantity", "sum")
        )
        .sort_values("Revenue", ascending=False)
        .head(10)
    )

    fig = px.bar(
        products.sort_values("Revenue", ascending=True),
        x="Revenue",
        y="product_name",
        orientation="h",
        title="Top 10 Products by Revenue",
        template="plotly_dark",
        text_auto=".2s"
    )

    fig.update_traces(
        marker_color="#8B5CF6"
    )

    fig.update_layout(
        paper_bgcolor="#0A0F1C",
        plot_bgcolor="#111827",
        font_color="#FFFFFF",
        xaxis_title="Revenue (₹)",
        yaxis_title="Product"
    )

    st.plotly_chart(fig, use_container_width=True)


# ==========================================
# TOP CUSTOMERS
# ==========================================

def display_top_customers(df):

    st.markdown(
        '<div class="section-title">👥 Top Customers</div>',
        unsafe_allow_html=True
    )

    customers = (
        df.groupby("customer_name", as_index=False)
        .agg(
            Total_Spending=("total_amount", "sum"),
            Total_Orders=("transaction_id", "nunique")
        )
        .sort_values("Total_Spending", ascending=False)
        .head(10)
    )

    fig = px.bar(
        customers.sort_values("Total_Spending", ascending=True),
        x="Total_Spending",
        y="customer_name",
        orientation="h",
        title="Top 10 Customers by Spending",
        template="plotly_dark"
    )

    fig.update_traces(
        marker_color="#10B981"
    )

    fig.update_layout(
        paper_bgcolor="#0A0F1C",
        plot_bgcolor="#111827",
        font_color="#FFFFFF",
        xaxis_title="Total Spending (₹)",
        yaxis_title="Customer"
    )

    st.plotly_chart(fig, use_container_width=True)


# ==========================================
# DETAILED DATA TABLE
# ==========================================

def display_detailed_data(df):

    st.markdown(
        '<div class="section-title">📋 Detailed Sales Data</div>',
        unsafe_allow_html=True
    )

    search_text = st.text_input(
        "Search Transactions",
        placeholder="Search by customer, product, city or transaction ID...",
        key="analytics_search"
    )

    display_df = df.copy()

    if search_text.strip():

        search_columns = [
            "transaction_id",
            "customer_name",
            "product_name",
            "city",
            "category",
            "region"
        ]

        mask = pd.Series(False, index=display_df.index)

        for column in search_columns:
            mask = mask | display_df[column].astype(str).str.contains(
                search_text,
                case=False,
                na=False,
                regex=False
            )

        display_df = display_df[mask]

    st.caption(f"Showing {len(display_df):,} records")

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    csv_data = display_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download Filtered Data (CSV)",
        data=csv_data,
        file_name="querygenius_analytics_data.csv",
        mime="text/csv",
        key="analytics_download"
    )


# ==========================================
# MAIN DATA ANALYTICS PAGE
# ==========================================

def render_data_analytics():

    apply_analytics_style()

    st.markdown(
        '<div class="analytics-title">📊 Data Analytics</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="analytics-subtitle">'
        'Analyze your business performance, revenue, customers and sales trends.'
        '</div>',
        unsafe_allow_html=True
    )

    df = load_sales_data()

    if df.empty:
        st.warning(
            "No sales data found. Please import data from the Data Upload page."
        )
        return

    filtered_df = apply_filters(df)

    st.divider()

    if filtered_df.empty:
        st.warning("No records found for the selected filters.")
        return

    display_kpis(filtered_df)

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        display_monthly_sales(filtered_df)

    with col2:
        display_category_chart(filtered_df)

    st.divider()

    col3, col4 = st.columns(2)

    with col3:
        display_region_chart(filtered_df)

    with col4:
        display_top_products(filtered_df)

    st.divider()

    display_top_customers(filtered_df)

    st.divider()

    display_detailed_data(filtered_df)