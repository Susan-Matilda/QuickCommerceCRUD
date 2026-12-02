import streamlit as st
import sqlite3
import mysql.connector
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="Quick Commerce | Order Management",
    page_icon="🛒",
    layout="wide"
)


# Header
st.markdown(
    '<h1 style="font-size: 2.6rem; font-weight: 750; margin-bottom: 1.2rem;">'
    'Quick-Commerce Order Management</h1>',
    unsafe_allow_html=True
)

# Database settings
st.sidebar.markdown("## 🛒 QuickCommerce")
st.sidebar.caption("ORDER MANAGEMENT SYSTEM")
st.sidebar.divider()
st.sidebar.markdown("### Database Settings")

database = st.sidebar.selectbox(
    "Select Database",
    ["SQLite", "MySQL"]
)

mysql_host = "localhost"
mysql_user = "root"
mysql_password = ""

if database == "MySQL":
    mysql_host = st.sidebar.text_input("Host", "localhost")
    mysql_user = st.sidebar.text_input("Username", "root")
    mysql_password = st.sidebar.text_input("Password", type="password")

# Keep the SQLite database beside this app.py file
DB_PATH = Path(__file__).resolve().parent / "quick_commerce.db"

def connect_database():
    if database == "SQLite":
        return sqlite3.connect(str(DB_PATH))

    return mysql.connector.connect(
        host=mysql_host,
        user=mysql_user,
        password=mysql_password,
        database="quick_commerce"
    )


# Insert order
def insert_order(customer, platform, category, value, rating, delay):
    conn = None
    cursor = None

    try:
        conn = connect_database()
        cursor = conn.cursor()

        if database == "SQLite":
            query = """INSERT INTO orders
            (customer_id, platform, product_category,
            order_value, customer_rating, delivery_delay)
            VALUES (?, ?, ?, ?, ?, ?)"""
        else:
            query = """INSERT INTO orders
            (customer_id, platform, product_category,
            order_value, customer_rating, delivery_delay)
            VALUES (%s, %s, %s, %s, %s, %s)"""

        cursor.execute(
            query,
            (customer, platform, category, value, rating, delay)
        )
        conn.commit()
        return True

    except Exception as e:
        if conn:
            conn.rollback()
        st.error(f"Error inserting record: {e}")
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# Retrieve all orders
def display_orders():
    conn = None
    cursor = None

    try:
        conn = connect_database()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders")
        records = cursor.fetchall()

        columns = [
            "Order ID", "Customer ID", "Platform",
            "Product Category", "Order Value",
            "Customer Rating", "Delivery Delay"
        ]
        return pd.DataFrame(records, columns=columns)

    except Exception as e:
        st.error(f"Error retrieving records: {e}")
        return pd.DataFrame()

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# Search orders
def search_orders(column, value):
    conn = None
    cursor = None

    allowed_columns = {
        "Platform": "platform",
        "Product Category": "product_category",
        "Delivery Delay": "delivery_delay",
        "Customer ID": "customer_id"
    }

    try:
        conn = connect_database()
        cursor = conn.cursor()

        if column == "Order ID":
            query = "SELECT * FROM orders WHERE order_id = ?"
            if database == "MySQL":
                query = "SELECT * FROM orders WHERE order_id = %s"
        else:
            field = allowed_columns[column]
            query = f"SELECT * FROM orders WHERE {field} = ?"
            if database == "MySQL":
                query = f"SELECT * FROM orders WHERE {field} = %s"

        cursor.execute(query, (value,))
        records = cursor.fetchall()

        columns = [
            "Order ID", "Customer ID", "Platform",
            "Product Category", "Order Value",
            "Customer Rating", "Delivery Delay"
        ]
        return pd.DataFrame(records, columns=columns)

    except Exception as e:
        st.error(f"Search error: {e}")
        return pd.DataFrame()

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# Update order
def update_order(order_id, customer, platform, category,
                 value, rating, delay):
    conn = None
    cursor = None

    try:
        conn = connect_database()
        cursor = conn.cursor()

        if database == "SQLite":
            query = """UPDATE orders SET
            customer_id=?, platform=?, product_category=?,
            order_value=?, customer_rating=?, delivery_delay=?
            WHERE order_id=?"""
        else:
            query = """UPDATE orders SET
            customer_id=%s, platform=%s, product_category=%s,
            order_value=%s, customer_rating=%s, delivery_delay=%s
            WHERE order_id=%s"""

        cursor.execute(
            query,
            (customer, platform, category, value,
             rating, delay, order_id)
        )

        if cursor.rowcount == 0:
            conn.rollback()
            return False

        conn.commit()
        return True

    except Exception as e:
        if conn:
            conn.rollback()
        st.error(f"Update error: {e}")
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# Delete order
def delete_order(order_id):
    conn = None
    cursor = None

    try:
        conn = connect_database()
        cursor = conn.cursor()

        if database == "SQLite":
            query = "DELETE FROM orders WHERE order_id=?"
        else:
            query = "DELETE FROM orders WHERE order_id=%s"

        cursor.execute(query, (order_id,))

        if cursor.rowcount == 0:
            conn.rollback()
            return False

        conn.commit()
        return True

    except Exception as e:
        if conn:
            conn.rollback()
        st.error(f"Delete error: {e}")
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# Check database connection
try:
    conn = connect_database()
    conn.close()
    st.sidebar.success(f"{database} Connected")
except Exception as e:
    st.error(f"Database connection failed: {e}")
    st.stop()

st.sidebar.divider()
st.sidebar.markdown(
    f'<div class="status-note">Connected database<br><b>{database}</b></div>',
    unsafe_allow_html=True
)

# Main navigation
home_tab, create_tab, view_tab, update_tab, delete_tab = st.tabs(
    ["Home", "Create Order", "View Orders", "Update Order", "Delete Order"]
)

# Home dashboard
with home_tab:
    st.markdown("## Dashboard")
    st.caption("Overview of orders stored in the selected database.")

    df = display_orders()

    if not df.empty:
        total_orders = len(df)
        total_value = df["Order Value"].sum()
        average_rating = df["Customer Rating"].mean()
        delayed_orders = (df["Delivery Delay"].astype(str).str.lower() == "yes").sum()

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Orders", f"{total_orders:,}", "All records")
        col2.metric("Total Order Value", f"₹{total_value:,.2f}", "Combined value")
        col3.metric("Average Rating", f"{average_rating:.2f} / 5", "Customer feedback")
        col4.metric("Delayed Orders", f"{delayed_orders:,}", "Delivery delay = Yes")

        st.markdown("")
        st.markdown("### Recent Orders")
        recent_df = df.tail(10).iloc[::-1]
        st.dataframe(recent_df, use_container_width=True, hide_index=True)

    else:
        st.info("No orders are available in this database yet. Use Create Order to add the first record.")


# Create order
with create_tab:
    st.markdown("## Create a New Order")
    st.caption("Enter the customer and delivery details to add an order.")

    with st.form("create_form", clear_on_submit=True):
        st.markdown("#### Customer and platform")
        col1, col2 = st.columns(2)

        with col1:
            customer = st.text_input("Customer ID", placeholder="Example: CUST101")
            platform = st.selectbox(
                "Platform",
                ["Blinkit", "JioMart", "Swiggy Instamart", "Zepto", "Amazon Fresh"]
            )
            category = st.selectbox(
                "Product Category",
                ["Groceries", "Fruits", "Vegetables", "Dairy",
                 "Beverages", "Snacks", "Household"]
            )

        with col2:
            value = st.number_input(
                "Order Value (₹)", min_value=0.01, step=10.0, format="%.2f"
            )
            rating = st.slider("Customer Rating", 1, 5, 3)
            delay = st.selectbox("Delivery Delay", ["No", "Yes"])

        st.divider()
        submitted = st.form_submit_button("Add Order", use_container_width=True)

        if submitted:
            if not customer.strip():
                st.error("Customer ID cannot be empty.")
            elif len(customer) > 20:
                st.error("Customer ID must be at most 20 characters.")
            elif insert_order(
                customer.strip(), platform, category, value, rating, delay
            ):
                st.success("Order added successfully!")


# View and search orders
with view_tab:
    st.markdown("## Orders")
    st.caption("Browse all records or search for a specific order.")

    df = display_orders()

    if not df.empty:
        st.markdown("### All Orders")
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.divider()
        st.markdown("### Search and filter")
        st.caption("Choose a field and enter or select the value you want to find.")

        col1, col2 = st.columns([1, 2])
        with col1:
            search_type = st.selectbox(
                "Search by",
                ["Order ID", "Customer ID", "Platform",
                 "Product Category", "Delivery Delay"]
            )

        with col2:
            if search_type == "Order ID":
                search_value = st.number_input(
                    "Enter Order ID", min_value=1, step=1
                )
            elif search_type == "Platform":
                search_value = st.selectbox(
                    "Select Platform",
                    ["Blinkit", "JioMart", "Swiggy Instamart",
                     "Zepto", "Amazon Fresh"]
                )
            elif search_type == "Product Category":
                search_value = st.selectbox(
                    "Select Category",
                    ["Groceries", "Fruits", "Vegetables", "Dairy",
                     "Beverages", "Snacks", "Household"]
                )
            elif search_type == "Delivery Delay":
                search_value = st.selectbox("Select Delay", ["Yes", "No"])
            else:
                search_value = st.text_input("Enter Customer ID")

        if st.button("Search Orders"):
            if search_type == "Customer ID" and not search_value.strip():
                st.warning("Enter a Customer ID.")
            else:
                result = search_orders(search_type, search_value)
                if not result.empty:
                    st.markdown("#### Search Results")
                    st.dataframe(result, use_container_width=True, hide_index=True)
                else:
                    st.warning("No matching records found.")
    else:
        st.info("No orders found in the selected database.")


# Update order
with update_tab:
    st.markdown("## Update an Order")
    st.caption("Select an existing order and edit its details.")

    df = display_orders()

    if not df.empty:
        st.markdown("### Choose the order")
        st.caption("Select an order using its ID, customer, platform and order value.")

        order_ids = df["Order ID"].tolist()
        order_id = st.selectbox(
            "Order to update",
            order_ids,
            format_func=lambda oid: (
                f"Order #{oid}  |  "
                f"{df.loc[df['Order ID'] == oid, 'Customer ID'].iloc[0]}  |  "
                f"{df.loc[df['Order ID'] == oid, 'Platform'].iloc[0]}  |  "
                f"₹{df.loc[df['Order ID'] == oid, 'Order Value'].iloc[0]:,.2f}"
            ),
            key="update_order_choice"
        )
        record = df[df["Order ID"] == order_id].iloc[0]
        st.markdown("### Edit order details")

        with st.form("update_form"):
            col1, col2 = st.columns(2)

            platforms = [
                "Blinkit", "JioMart", "Swiggy Instamart",
                "Zepto", "Amazon Fresh"
            ]
            categories = [
                "Groceries", "Fruits", "Vegetables", "Dairy",
                "Beverages", "Snacks", "Household"
            ]

            with col1:
                customer = st.text_input(
                    "Customer ID", value=str(record["Customer ID"])
                )
                platform_value = record["Platform"]
                platform = st.selectbox(
                    "Platform",
                    platforms,
                    index=platforms.index(platform_value) if platform_value in platforms else 0
                )
                category_value = record["Product Category"]
                category = st.selectbox(
                    "Product Category",
                    categories,
                    index=categories.index(category_value) if category_value in categories else 0
                )

            with col2:
                value = st.number_input(
                    "Order Value (₹)",
                    min_value=0.01,
                    value=max(0.01, float(record["Order Value"]))
                )
                rating = st.slider(
                    "Customer Rating", 1, 5,
                    int(record["Customer Rating"])
                )
                delay_value = str(record["Delivery Delay"])
                delay = st.selectbox(
                    "Delivery Delay",
                    ["Yes", "No"],
                    index=["Yes", "No"].index(delay_value) if delay_value in ["Yes", "No"] else 1
                )

            submitted = st.form_submit_button("Save Changes", use_container_width=True)

            if submitted:
                if not customer.strip():
                    st.error("Customer ID cannot be empty.")
                elif len(customer) > 20:
                    st.error("Customer ID must be at most 20 characters.")
                elif update_order(
                    order_id, customer.strip(), platform,
                    category, value, rating, delay
                ):
                    st.success("Order updated successfully!")
                else:
                    st.warning("No changes were made or order not found.")
    else:
        st.info("No orders are available to update.")


# Delete order
with delete_tab:
    st.markdown("## Delete Order")

    df = display_orders()

    if not df.empty:
        order_ids = df["Order ID"].tolist()

        order_id = st.selectbox(
            "Select Order",
            order_ids,
            format_func=lambda oid: (
                f"Order #{oid} | "
                f"{df.loc[df['Order ID'] == oid, 'Customer ID'].iloc[0]} | "
                f"{df.loc[df['Order ID'] == oid, 'Platform'].iloc[0]} | "
                f"₹{df.loc[df['Order ID'] == oid, 'Order Value'].iloc[0]:,.2f}"
            ),
            key="delete_order_choice"
        )

        selected_order = df[df["Order ID"] == order_id]

        st.markdown("### Order Details")
        st.dataframe(selected_order, use_container_width=True, hide_index=True)

        st.markdown("**Do you want to delete this order?**")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Yes, Delete Order", type="primary"):
                if delete_order(order_id):
                    st.success(f"Order #{order_id} deleted successfully!")
                    st.rerun()
                else:
                    st.error("Unable to delete the order.")

        with col2:
            if st.button("Cancel"):
                st.rerun()

    else:
        st.info("No orders available.")