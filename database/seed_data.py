"""
QueryGenius AI - Synthetic Sales Data Generator
Generates realistic Indian business sales records.
"""

import random
import sqlite3
from datetime import datetime, timedelta

from database.db_manager import DatabaseManager


# Reproducible sample data
random.seed(42)

DB = DatabaseManager()

CUSTOMERS = [
    ("Priya Sharma", "Female", 25, "Pune", "Maharashtra", "West"),
    ("Rohit Patil", "Male", 30, "Mumbai", "Maharashtra", "West"),
    ("Sneha More", "Female", 27, "Nashik", "Maharashtra", "West"),
    ("Amit Desai", "Male", 35, "Bengaluru", "Karnataka", "South"),
    ("Neha Joshi", "Female", 29, "Delhi", "Delhi", "North"),
    ("Rahul Verma", "Male", 32, "Hyderabad", "Telangana", "South"),
    ("Pooja Kulkarni", "Female", 24, "Nagpur", "Maharashtra", "West"),
    ("Akash Gupta", "Male", 28, "Jaipur", "Rajasthan", "North"),
    ("Anjali Shah", "Female", 31, "Ahmedabad", "Gujarat", "West"),
    ("Karan Mehta", "Male", 26, "Chennai", "Tamil Nadu", "South"),
    ("Snehal Pawar", "Female", 23, "Kolhapur", "Maharashtra", "West"),
    ("Vikas Singh", "Male", 38, "Lucknow", "Uttar Pradesh", "North"),
    ("Riya Kapoor", "Female", 22, "Chandigarh", "Chandigarh", "North"),
    ("Sagar Jadhav", "Male", 33, "Aurangabad", "Maharashtra", "West"),
    ("Meera Nair", "Female", 29, "Kochi", "Kerala", "South"),
]

PRODUCTS = [
    ("P001", "Wireless Headphones", "Electronics", "Audio", 2500),
    ("P002", "Smartphone X1", "Electronics", "Mobile", 18000),
    ("P003", "Smartwatch Pro", "Electronics", "Wearables", 5000),
    ("P004", "Laptop Pro", "Electronics", "Computers", 55000),
    ("P005", "Bluetooth Speaker", "Electronics", "Audio", 3200),
    ("P006", "Men's Casual Shirt", "Fashion", "Clothing", 1200),
    ("P007", "Women's Kurti", "Fashion", "Clothing", 950),
    ("P008", "Running Shoes", "Fashion", "Footwear", 2800),
    ("P009", "Leather Wallet", "Fashion", "Accessories", 850),
    ("P010", "Travel Backpack", "Fashion", "Bags", 2200),
    ("P011", "Sofa Set", "Home & Living", "Furniture", 25000),
    ("P012", "LED Table Lamp", "Home & Living", "Lighting", 1500),
    ("P013", "Dinner Set", "Home & Living", "Kitchenware", 3500),
    ("P014", "Face Serum", "Beauty & Health", "Skincare", 750),
    ("P015", "Hair Care Kit", "Beauty & Health", "Haircare", 1100),
    ("P016", "Fitness Band", "Electronics", "Wearables", 2200),
    ("P017", "Office Chair", "Home & Living", "Furniture", 7500),
    ("P018", "Sunglasses", "Fashion", "Accessories", 1800),
]

PAYMENT_METHODS = [
    "UPI",
    "Credit Card",
    "Debit Card",
    "Cash",
    "Net Banking",
]

ORDER_STATUSES = [
    "Success",
    "Success",
    "Success",
    "Pending",
    "Cancelled",
    "Returned",
]

SALES_CHANNELS = [
    "Online",
    "Offline",
    "Mobile App",
    "Website",
]


def generate_transaction(transaction_number):
    """Generate one synthetic sales transaction."""

    customer = random.choice(CUSTOMERS)
    product = random.choice(PRODUCTS)

    customer_name, gender, age, city, state, region = customer

    (
        product_id,
        product_name,
        category,
        sub_category,
        unit_price,
    ) = product

    quantity = random.randint(1, 5)

    discount = round(random.uniform(0, 0.25), 2)

    total_amount = round(
        quantity * unit_price * (1 - discount), 2
    )

    start_date = datetime.now() - timedelta(days=730)
    random_days = random.randint(0, 730)

    transaction_date = (
        start_date + timedelta(days=random_days)
    ).strftime("%Y-%m-%d")

    return (
        transaction_date,
        f"CUST{random.randint(1000, 1899)}",
        customer_name,
        gender,
        age,
        city,
        state,
        region,
        product_id,
        product_name,
        category,
        sub_category,
        quantity,
        unit_price,
        discount,
        total_amount,
        random.choice(PAYMENT_METHODS),
        random.choice(ORDER_STATUSES),
        random.choice(SALES_CHANNELS),
    )


def seed_database(record_count=1500, force=False):
    """
    Create sample sales records.

    Existing records are preserved unless force=True.
    """

    if record_count < 1:
        raise ValueError("record_count must be at least 1.")

    DB.initialize_database()

    existing_count = DB.get_table_row_count(
        "sales_transactions"
    )

    if existing_count > 0 and not force:
        print(
            f"Database already contains {existing_count} records."
        )
        print("Existing data has been preserved.")
        return existing_count

    insert_query = """
        INSERT INTO sales_transactions (
            transaction_date,
            customer_id,
            customer_name,
            gender,
            age,
            city,
            state,
            region,
            product_id,
            product_name,
            category,
            sub_category,
            quantity,
            unit_price,
            discount,
            total_amount,
            payment_method,
            order_status,
            sales_channel
        )
        VALUES (
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
            ?, ?, ?, ?, ?, ?, ?, ?, ?
        )
    """

    records = [
        generate_transaction(index)
        for index in range(1, record_count + 1)
    ]

    with DB.get_connection() as connection:

        if force:
            connection.execute(
                "DELETE FROM sales_transactions"
            )

        connection.executemany(
            insert_query,
            records
        )

    final_count = DB.get_table_row_count(
        "sales_transactions"
    )

    print("=" * 50)
    print("QUERYGENIUS AI - DATABASE SEEDING")
    print("=" * 50)
    print(f"Records generated : {record_count}")
    print(f"Total records     : {final_count}")
    print(f"Database location: {DB.db_path}")
    print("Status            : SUCCESS")
    print("=" * 50)

    return final_count


if __name__ == "__main__":
    seed_database(record_count=1500)