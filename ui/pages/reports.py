import sqlite3
from pathlib import Path
from io import BytesIO

import streamlit as st
import pandas as pd
import plotly.express as px


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

DB_PATH = Path(__file__).resolve().parents[2] / "database" / "business_sales.db"


# ==========================================
# LOAD DATABASE
# ==========================================

@st.cache_data(ttl=60)
def load_report_data():

    if not DB_PATH.exists():
        return pd.DataFrame()

    try:
        with sqlite3.connect(DB_PATH) as connection:
            df = pd.read_sql_query(
                "SELECT * FROM sales_transactions",
                connection
            )

        df["transaction_date"] = pd.to_datetime(
            df["transaction_date"],
            errors="coerce"
        )

        return df

    except Exception as error:
        st.error(f"Database Error: {error}")
        return pd.DataFrame()


# ==========================================
# FORMAT FUNCTIONS
# ==========================================

def format_currency(value):
    return f"₹{value:,.2f}"


def create_pdf_report(summary, monthly, category, top_products):

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle
    )

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(
        Paragraph("QueryGenius AI - Business Report", styles["Title"])
    )

    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph("Revenue Summary", styles["Heading2"])
    )

    summary_data = [
        ["Metric", "Value"],
        ["Total Revenue", f"INR {summary['revenue']:,.2f}"],
        ["Total Orders", f"{summary['orders']:,}"],
        ["Total Customers", f"{summary['customers']:,}"],
        ["Average Order Value", f"INR {summary['aov']:,.2f}"]
    ]

    summary_table = Table(summary_data, colWidths=[220, 220])

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0D1423")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    elements.append(summary_table)
    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph("Monthly Sales Report", styles["Heading2"])
    )

    monthly_data = [["Month", "Revenue", "Orders"]]

    for _, row in monthly.iterrows():
        monthly_data.append([
            str(row["Month"]),
            f"INR {row['Revenue']:,.2f}",
            str(row["Orders"])
        ])

    monthly_table = Table(monthly_data)

    monthly_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0D1423")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 6)
    ]))

    elements.append(monthly_table)
    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph("Category-wise Revenue", styles["Heading2"])
    )

    category_data = [["Category", "Revenue"]]

    for _, row in category.iterrows():
        category_data.append([
            str(row["category"]),
            f"INR {row['Revenue']:,.2f}"
        ])

    category_table = Table(category_data)

    category_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0D1423")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 6)
    ]))

    elements.append(category_table)
    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph("Top Performing Products", styles["Heading2"])
    )

    product_data = [["Product", "Revenue"]]

    for _, row in top_products.iterrows():
        product_data.append([
            str(row["product_name"]),
            f"INR {row['Revenue']:,.2f}"
        ])

    product_table = Table(product_data)

    product_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0D1423")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 6)
    ]))

    elements.append(product_table)

    document.build(elements)

    buffer.seek(0)

    return buffer.getvalue()


# ==========================================
# MAIN REPORT PAGE
# ==========================================

def render_reports():

    st.markdown("## 📑 Reports & Export")

    st.markdown(
        '<div style="color:#94A3B8;">'
        'Generate business reports and download your sales data.'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    df = load_report_data()

    if df.empty:
        st.warning("No sales records available in the database.")
        return

    # ======================================
    # DATE FILTER
    # ======================================

    st.markdown("### 📅 Report Filters")

    valid_dates = df["transaction_date"].dropna()

    if valid_dates.empty:
        st.warning("No valid transaction dates available.")
        return

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input(
            "Start Date",
            value=valid_dates.min().date(),
            key="report_start_date"
        )

    with col2:
        end_date = st.date_input(
            "End Date",
            value=valid_dates.max().date(),
            key="report_end_date"
        )

    if start_date > end_date:
        st.error("Start Date cannot be later than End Date.")
        return

    filtered_df = df[
        (df["transaction_date"].dt.date >= start_date) &
        (df["transaction_date"].dt.date <= end_date)
    ].copy()

    if filtered_df.empty:
        st.warning("No records found for the selected date range.")
        return

    st.markdown("---")

    # ======================================
    # REVENUE SUMMARY
    # ======================================

    st.markdown("### 💰 Revenue Summary")

    revenue = filtered_df["total_amount"].sum()
    orders = len(filtered_df)
    customers = filtered_df["customer_id"].nunique()
    aov = revenue / orders if orders else 0

    k1, k2, k3, k4 = st.columns(4)

    metrics = [
        (k1, "Total Revenue", format_currency(revenue)),
        (k2, "Total Orders", f"{orders:,}"),
        (k3, "Total Customers", f"{customers:,}"),
        (k4, "Average Order Value", format_currency(aov))
    ]

    for col, label, value in metrics:

        with col:
            st.metric(label, value)

    st.markdown("---")

    # ======================================
    # MONTHLY SALES REPORT
    # ======================================

    st.markdown("### 📈 Monthly Sales Report")

    monthly_data = filtered_df.copy()

    monthly_data["Month"] = (
        monthly_data["transaction_date"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly_report = (
        monthly_data.groupby("Month")
        .agg(
            Revenue=("total_amount", "sum"),
            Orders=("transaction_id", "count")
        )
        .reset_index()
        .sort_values("Month")
    )

    fig_monthly = px.bar(
        monthly_report,
        x="Month",
        y="Revenue",
        title="Monthly Revenue Performance",
        text_auto=".2s"
    )

    fig_monthly.update_layout(
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="#F8FAFC",
        height=350
    )

    st.plotly_chart(fig_monthly, width="stretch")

    st.dataframe(
        monthly_report.style.format({
            "Revenue": "₹{:,.2f}"
        }),
        width="stretch",
        hide_index=True
    )

    st.markdown("---")

    # ======================================
    # CATEGORY-WISE REPORT
    # ======================================

    st.markdown("### 🛍️ Category-wise Revenue Report")

    category_report = (
        filtered_df.groupby("category")["total_amount"]
        .sum()
        .reset_index()
        .rename(columns={"total_amount": "Revenue"})
        .sort_values("Revenue", ascending=False)
    )

    category_col1, category_col2 = st.columns(2)

    with category_col1:

        fig_category = px.pie(
            category_report,
            names="category",
            values="Revenue",
            hole=0.55,
            title="Revenue Distribution by Category"
        )

        fig_category.update_layout(
            paper_bgcolor="#111827",
            plot_bgcolor="#111827",
            font_color="#F8FAFC",
            height=350
        )

        st.plotly_chart(fig_category, width="stretch")

    with category_col2:

        st.dataframe(
            category_report.style.format({
                "Revenue": "₹{:,.2f}"
            }),
            width="stretch",
            hide_index=True
        )

    st.markdown("---")

    # ======================================
    # SALES PERFORMANCE REPORT
    # ======================================

    st.markdown("### 🏆 Sales Performance Report")

    top_products = (
        filtered_df.groupby("product_name")["total_amount"]
        .sum()
        .reset_index()
        .rename(columns={"total_amount": "Revenue"})
        .sort_values("Revenue", ascending=False)
        .head(10)
    )

    top_customers = (
        filtered_df.groupby("customer_name")["total_amount"]
        .sum()
        .reset_index()
        .rename(columns={"total_amount": "Revenue"})
        .sort_values("Revenue", ascending=False)
        .head(10)
    )

    performance_col1, performance_col2 = st.columns(2)

    with performance_col1:

        st.markdown("**Top 10 Performing Products**")

        st.dataframe(
            top_products.style.format({
                "Revenue": "₹{:,.2f}"
            }),
            width="stretch",
            hide_index=True
        )

    with performance_col2:

        st.markdown("**Top 10 Customers**")

        st.dataframe(
            top_customers.style.format({
                "Revenue": "₹{:,.2f}"
            }),
            width="stretch",
            hide_index=True
        )

    st.markdown("---")

    # ======================================
    # DATA EXPORT
    # ======================================

    st.markdown("### 📥 Download Reports")

    csv_data = filtered_df.to_csv(index=False).encode("utf-8-sig")

    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        filtered_df.to_excel(
            writer,
            sheet_name="Sales Data",
            index=False
        )

        monthly_report.to_excel(
            writer,
            sheet_name="Monthly Report",
            index=False
        )

        category_report.to_excel(
            writer,
            sheet_name="Category Report",
            index=False
        )

        top_products.to_excel(
            writer,
            sheet_name="Top Products",
            index=False
        )

        top_customers.to_excel(
            writer,
            sheet_name="Top Customers",
            index=False
        )

    pdf_summary = {
        "revenue": revenue,
        "orders": orders,
        "customers": customers,
        "aov": aov
    }

    download1, download2, download3 = st.columns(3)

    with download1:

        st.download_button(
            "📄 Download CSV",
            data=csv_data,
            file_name="QueryGenius_Sales_Report.csv",
            mime="text/csv",
            width="stretch"
        )

    with download2:

        st.download_button(
            "📊 Download Excel",
            data=excel_buffer.getvalue(),
            file_name="QueryGenius_Sales_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch"
        )

    with download3:

        try:

            pdf_data = create_pdf_report(
                pdf_summary,
                monthly_report,
                category_report,
                top_products
            )

            st.download_button(
                "📕 Download PDF",
                data=pdf_data,
                file_name="QueryGenius_Business_Report.pdf",
                mime="application/pdf",
                width="stretch"
            )

        except ImportError:

            st.warning(
                "PDF export requires reportlab. "
                "We will install it if it is missing."
            )

    st.markdown("---")

    st.success(
        f"Reports generated successfully for {len(filtered_df):,} transactions."
    )