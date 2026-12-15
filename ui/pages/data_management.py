import streamlit as st
import pandas as pd
import io
from datetime import date
from database.db_manager import db_manager


# ==========================================
# PAGE STYLING
# ==========================================

def apply_style():
    st.markdown("""
    <style>
    .management-title {
        color: #00E5FF;
        font-size: 30px;
        font-weight: 800;
    }

    .management-subtitle {
        color: #94A3B8;
        font-size: 14px;
        margin-bottom: 20px;
    }

    div[data-testid="stMetric"] {
        background: #111827;
        border: 1px solid #263449;
        padding: 16px;
        border-radius: 12px;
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
    """, unsafe_allow_html=True)


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

COLUMNS = [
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


def load_records():
    try:
        records = db_manager.fetch_all(
            "SELECT * FROM sales_transactions ORDER BY transaction_id DESC"
        )
        return pd.DataFrame(records, columns=COLUMNS)

    except Exception as error:
        st.error(f"Database Error: {error}")
        return pd.DataFrame(columns=COLUMNS)


def insert_record(record):
    placeholders = ", ".join(["?"] * len(COLUMNS))
    column_names = ", ".join(COLUMNS)

    query = f"""
        INSERT INTO sales_transactions ({column_names})
        VALUES ({placeholders})
    """

    with db_manager.get_connection() as connection:
        connection.execute(
            query,
            tuple(record[column] for column in COLUMNS)
        )


def update_record(transaction_id, record):
    update_columns = [
        column for column in COLUMNS
        if column != "transaction_id"
    ]

    set_clause = ", ".join(
        [f"{column} = ?" for column in update_columns]
    )

    query = f"""
        UPDATE sales_transactions
        SET {set_clause}
        WHERE transaction_id = ?
    """

    values = [record[column] for column in update_columns]
    values.append(transaction_id)

    with db_manager.get_connection() as connection:
        cursor = connection.execute(query, values)

        if cursor.rowcount == 0:
            raise ValueError("Record not found.")


def delete_record(transaction_id):
    with db_manager.get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM sales_transactions WHERE transaction_id = ?",
            (transaction_id,)
        )

        if cursor.rowcount == 0:
            raise ValueError("Record not found.")


# ==========================================
# VALIDATION
# ==========================================

def validate_record(record):
    if not record["customer_id"].strip():
        return "Customer ID is required."

    if not record["customer_name"].strip():
        return "Customer Name is required."

    if not record["product_name"].strip():
        return "Product Name is required."

    if record["quantity"] <= 0:
        return "Quantity must be greater than zero."

    if record["unit_price"] < 0:
        return "Unit Price cannot be negative."

    if record["discount"] < 0:
        return "Discount cannot be negative."

    if record["total_amount"] < 0:
        return "Total Amount cannot be negative."

    if record["age"] < 0:
        return "Age cannot be negative."

    return None


# ==========================================
# RECORD FORM
# ==========================================

def create_record_form(prefix, existing=None):
    existing = existing or {}

    with st.form(f"{prefix}_record_form"):

        st.markdown("#### Transaction Information")

        col1, col2, col3 = st.columns(3)

        with col1:
            transaction_id = st.number_input(
                "Transaction ID",
                min_value=1,
                value=int(existing.get("transaction_id", 1506)),
                step=1,
                disabled=(prefix == "edit")
            )

            transaction_date = st.date_input(
                "Transaction Date",
                value=(
                    pd.to_datetime(existing["transaction_date"]).date()
                    if existing.get("transaction_date")
                    else date.today()
                )
            )

            customer_id = st.text_input(
                "Customer ID",
                value=str(existing.get("customer_id", ""))
            )

            customer_name = st.text_input(
                "Customer Name",
                value=str(existing.get("customer_name", ""))
            )

            gender_options = ["Male", "Female", "Other"]
            current_gender = existing.get("gender")

            gender = st.selectbox(
                "Gender",
                gender_options,
                index=(
                    gender_options.index(current_gender)
                    if current_gender in gender_options
                    else 0
                )
            )

            age = st.number_input(
                "Age",
                min_value=0,
                max_value=120,
                value=int(existing.get("age") or 18)
            )

        with col2:
            city = st.text_input(
                "City",
                value=str(existing.get("city") or "")
            )

            state = st.text_input(
                "State",
                value=str(existing.get("state") or "")
            )

            region_options = [
                "North", "South", "East", "West", "Central"
            ]

            current_region = existing.get("region")

            region = st.selectbox(
                "Region",
                region_options,
                index=(
                    region_options.index(current_region)
                    if current_region in region_options
                    else 0
                )
            )

            product_id = st.text_input(
                "Product ID",
                value=str(existing.get("product_id") or "")
            )

            product_name = st.text_input(
                "Product Name",
                value=str(existing.get("product_name", ""))
            )

            category = st.text_input(
                "Category",
                value=str(existing.get("category") or "")
            )

            sub_category = st.text_input(
                "Sub Category",
                value=str(existing.get("sub_category") or "")
            )

        with col3:
            quantity = st.number_input(
                "Quantity",
                min_value=1,
                value=max(1, int(existing.get("quantity") or 1))
            )

            unit_price = st.number_input(
                "Unit Price",
                min_value=0.0,
                value=float(existing.get("unit_price") or 0),
                step=100.0
            )

            discount = st.number_input(
                "Discount",
                min_value=0.0,
                value=float(existing.get("discount") or 0),
                step=10.0
            )

            total_amount = st.number_input(
                "Total Amount",
                min_value=0.0,
                value=float(existing.get("total_amount") or 0),
                step=100.0
            )

            payment_options = [
                "Cash", "Credit Card", "Debit Card",
                "UPI", "Net Banking"
            ]

            current_payment = existing.get("payment_method")

            payment_method = st.selectbox(
                "Payment Method",
                payment_options,
                index=(
                    payment_options.index(current_payment)
                    if current_payment in payment_options
                    else 0
                )
            )

            status_options = [
                "Completed", "Pending", "Cancelled", "Returned"
            ]

            current_status = existing.get("order_status")

            order_status = st.selectbox(
                "Order Status",
                status_options,
                index=(
                    status_options.index(current_status)
                    if current_status in status_options
                    else 0
                )
            )

            channel_options = [
                "Online", "Offline", "Mobile App", "Website"
            ]

            current_channel = existing.get("sales_channel")

            sales_channel = st.selectbox(
                "Sales Channel",
                channel_options,
                index=(
                    channel_options.index(current_channel)
                    if current_channel in channel_options
                    else 0
                )
            )

        submitted = st.form_submit_button(
            "Save Record",
            use_container_width=True
        )

        record = {
            "transaction_id": int(transaction_id),
            "transaction_date": transaction_date.isoformat(),
            "customer_id": customer_id.strip(),
            "customer_name": customer_name.strip(),
            "gender": gender,
            "age": int(age),
            "city": city.strip(),
            "state": state.strip(),
            "region": region,
            "product_id": product_id.strip(),
            "product_name": product_name.strip(),
            "category": category.strip(),
            "sub_category": sub_category.strip(),
            "quantity": int(quantity),
            "unit_price": float(unit_price),
            "discount": float(discount),
            "total_amount": float(total_amount),
            "payment_method": payment_method,
            "order_status": order_status,
            "sales_channel": sales_channel
        }

        return submitted, record


# ==========================================
# SUMMARY CARDS
# ==========================================

def display_summary(df):
    total_records = len(df)
    total_revenue = df["total_amount"].sum()
    total_customers = df["customer_id"].nunique()
    total_units = df["quantity"].sum()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Records", f"{total_records:,}")
    col2.metric("Total Revenue", f"₹{total_revenue:,.0f}")
    col3.metric("Total Customers", f"{total_customers:,}")
    col4.metric("Units Sold", f"{total_units:,}")


# ==========================================
# VIEW AND SEARCH RECORDS
# ==========================================

def display_records(df):
    st.markdown(
        '<div class="section-title">📋 All Sales Records</div>',
        unsafe_allow_html=True
    )

    search = st.text_input(
        "🔍 Search Records",
        placeholder="Search transaction, customer, product, city...",
        key="management_search"
    )

    filtered = df.copy()

    if search.strip():
        mask = pd.Series(False, index=filtered.index)

        for column in [
            "transaction_id",
            "customer_name",
            "customer_id",
            "product_name",
            "city",
            "category"
        ]:
            mask |= filtered[column].astype(str).str.contains(
                search,
                case=False,
                na=False,
                regex=False
            )

        filtered = filtered[mask]

    col1, col2, col3 = st.columns(3)

    with col1:
        categories = sorted(
            filtered["category"].dropna().unique().tolist()
        )

        selected_category = st.selectbox(
            "Category Filter",
            ["All"] + categories,
            key="management_category_filter"
        )

    with col2:
        regions = sorted(
            filtered["region"].dropna().unique().tolist()
        )

        selected_region = st.selectbox(
            "Region Filter",
            ["All"] + regions,
            key="management_region_filter"
        )

    with col3:
        statuses = sorted(
            filtered["order_status"].dropna().unique().tolist()
        )

        selected_status = st.selectbox(
            "Order Status Filter",
            ["All"] + statuses,
            key="management_status_filter"
        )

    if selected_category != "All":
        filtered = filtered[
            filtered["category"] == selected_category
        ]

    if selected_region != "All":
        filtered = filtered[
            filtered["region"] == selected_region
        ]

    if selected_status != "All":
        filtered = filtered[
            filtered["order_status"] == selected_status
        ]

    st.caption(
        f"Displaying {len(filtered):,} of {len(df):,} records"
    )

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    col1, col2 = st.columns(2)

    with col1:
        csv_data = filtered.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Export CSV",
            data=csv_data,
            file_name="querygenius_records.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col2:
        excel_buffer = io.BytesIO()

        with pd.ExcelWriter(
            excel_buffer,
            engine="openpyxl"
        ) as writer:
            filtered.to_excel(
                writer,
                index=False,
                sheet_name="Sales Records"
            )

        st.download_button(
            "⬇️ Export Excel",
            data=excel_buffer.getvalue(),
            file_name="querygenius_records.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )


# ==========================================
# ADD RECORD
# ==========================================

def add_record_page():
    st.markdown(
        '<div class="section-title">➕ Add New Record</div>',
        unsafe_allow_html=True
    )

    submitted, record = create_record_form("add")

    if submitted:
        error = validate_record(record)

        if error:
            st.error(error)
            return

        try:
            insert_record(record)
            st.success("New record added successfully!")
            st.rerun()

        except Exception as error:
            if "UNIQUE constraint failed" in str(error):
                st.error("Transaction ID already exists.")
            else:
                st.error(f"Unable to add record: {error}")


# ==========================================
# EDIT RECORD
# ==========================================

def edit_record_page(df):
    st.markdown(
        '<div class="section-title">✏️ Edit Existing Record</div>',
        unsafe_allow_html=True
    )

    if df.empty:
        st.info("No records available.")
        return

    transaction_ids = sorted(
        df["transaction_id"].dropna().astype(int).tolist()
    )

    selected_id = st.selectbox(
        "Select Transaction ID",
        transaction_ids,
        key="edit_transaction_id"
    )

    existing = df[
        df["transaction_id"] == selected_id
    ].iloc[0].to_dict()

    submitted, record = create_record_form("edit", existing)

    if submitted:
        error = validate_record(record)

        if error:
            st.error(error)
            return

        try:
            update_record(selected_id, record)
            st.success("Record updated successfully!")
            st.rerun()

        except Exception as error:
            st.error(f"Unable to update record: {error}")


# ==========================================
# DELETE RECORD
# ==========================================

def delete_record_page(df):
    st.markdown(
        '<div class="section-title">🗑️ Delete Record</div>',
        unsafe_allow_html=True
    )

    if df.empty:
        st.info("No records available.")
        return

    transaction_ids = sorted(
        df["transaction_id"].dropna().astype(int).tolist()
    )

    selected_id = st.selectbox(
        "Select Transaction ID to Delete",
        transaction_ids,
        key="delete_transaction_id"
    )

    selected_record = df[
        df["transaction_id"] == selected_id
    ].iloc[0]

    st.warning(
        f"Customer: {selected_record['customer_name']} | "
        f"Product: {selected_record['product_name']} | "
        f"Amount: ₹{selected_record['total_amount']:,.2f}"
    )

    confirm = st.checkbox(
        "I confirm that I want to permanently delete this record.",
        key="confirm_delete"
    )

    if st.button(
        "🗑️ Delete Selected Record",
        disabled=not confirm,
        use_container_width=True
    ):
        try:
            delete_record(selected_id)
            st.success("Record deleted successfully!")
            st.session_state["confirm_delete"] = False
            st.rerun()

        except Exception as error:
            st.error(f"Unable to delete record: {error}")


# ==========================================
# MAIN DATA MANAGEMENT PAGE
# ==========================================

def render_data_management():
    apply_style()

    st.markdown(
        '<div class="management-title">📋 Data Management</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="management-subtitle">'
        'Manage, edit, search and organize your business records.'
        '</div>',
        unsafe_allow_html=True
    )

    df = load_records()

    if df.empty:
        st.warning("No sales records found in the database.")
        st.info("Please upload data from the Data Upload page.")
        return

    display_summary(df)

    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 View Records",
        "➕ Add Record",
        "✏️ Edit Record",
        "🗑️ Delete Record"
    ])

    with tab1:
        display_records(df)

    with tab2:
        add_record_page()

    with tab3:
        edit_record_page(df)

    with tab4:
        delete_record_page(df)