
import sqlite3
import mysql.connector

def connect_database(choice):
    if choice == 1:
        conn = sqlite3.connect("quick_commerce.db")
        cursor = conn.cursor()
        print("\nConnected to SQLite database")
        return conn, cursor, "?"

    elif choice == 2:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password=input("Enter MySQL password: ")
        )
        cursor = conn.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS quick_commerce")
        cursor.close()
        conn.close()

        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password=input("Enter MySQL password again: "),
            database="quick_commerce"
        )
        cursor = conn.cursor()
        print("\nConnected to MySQL database")
        return conn, cursor, "%s"

    else:
        print("Invalid choice")
        return None, None, None


def create_table(conn, cursor, choice):
    if choice == 1:
        query = """CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT,
            platform TEXT,
            product_category TEXT,
            order_value REAL,
            customer_rating INTEGER,
            delivery_delay TEXT
        )"""
    else:
        query = """CREATE TABLE IF NOT EXISTS orders (
            order_id INT AUTO_INCREMENT PRIMARY KEY,
            customer_id VARCHAR(20),
            platform VARCHAR(30),
            product_category VARCHAR(30),
            order_value FLOAT,
            customer_rating INT,
            delivery_delay VARCHAR(5)
        )"""

    cursor.execute(query)
    conn.commit()
    print("Orders table created successfully")


def insert_order(conn, cursor, placeholder):
    print("\nEnter Order Details")
    customer_id = input("Customer ID: ")
    platform = input("Platform: ")
    category = input("Product Category: ")
    value = float(input("Order Value: "))
    rating = int(input("Customer Rating (1-5): "))
    delay = input("Delivery Delay (Yes/No): ")

    query = f"""INSERT INTO orders
    (customer_id, platform, product_category, order_value,
    customer_rating, delivery_delay)
    VALUES ({placeholder}, {placeholder}, {placeholder},
    {placeholder}, {placeholder}, {placeholder})"""

    try:
        cursor.execute(query, (
            customer_id, platform, category, value, rating, delay
        ))
        conn.commit()
        print("Order inserted successfully")
    except Exception as e:
        conn.rollback()
        print("Error:", e)


def display_orders(cursor):
    cursor.execute("SELECT * FROM orders")
    records = cursor.fetchall()

    print("\nOrder Records")
    if records:
        for row in records:
            print(row)
    else:
        print("No records found")


def search_orders(cursor, placeholder):
    platform = input("Enter platform to search: ")

    query = f"SELECT * FROM orders WHERE platform = {placeholder}"
    cursor.execute(query, (platform,))
    records = cursor.fetchall()

    if records:
        print("\nMatching Orders")
        for row in records:
            print(row)
    else:
        print("No matching orders found")


def update_order(conn, cursor, placeholder):
    order_id = int(input("Enter Order ID to update: "))

    query = f"""UPDATE orders
    SET platform = {placeholder},
    product_category = {placeholder},
    order_value = {placeholder},
    customer_rating = {placeholder},
    delivery_delay = {placeholder}
    WHERE order_id = {placeholder}"""

    platform = input("New Platform: ")
    category = input("New Product Category: ")
    value = float(input("New Order Value: "))
    rating = int(input("New Customer Rating: "))
    delay = input("New Delivery Delay (Yes/No): ")

    try:
        cursor.execute(query, (
            platform, category, value, rating, delay, order_id
        ))
        conn.commit()

        if cursor.rowcount > 0:
            print("Order updated successfully")
        else:
            print("Order ID not found")
    except Exception as e:
        conn.rollback()
        print("Error:", e)


def delete_order(conn, cursor, placeholder):
    order_id = int(input("Enter Order ID to delete: "))

    query = f"DELETE FROM orders WHERE order_id = {placeholder}"

    try:
        cursor.execute(query, (order_id,))
        conn.commit()

        if cursor.rowcount > 0:
            print("Order deleted successfully")
        else:
            print("Order ID not found")
    except Exception as e:
        conn.rollback()
        print("Error:", e)


def main():
    print("QUICK-COMMERCE ORDER MANAGEMENT")
    print("1. SQLite")
    print("2. MySQL")

    choice = int(input("Select Database: "))

    conn, cursor, placeholder = connect_database(choice)

    if conn is None:
        return

    try:
        create_table(conn, cursor, choice)

        while True:
            print("\n1. Insert Order")
            print("2. Display All Orders")
            print("3. Search Orders by Platform")
            print("4. Update Order")
            print("5. Delete Order")
            print("6. Exit")

            option = int(input("Enter your choice: "))

            if option == 1:
                insert_order(conn, cursor, placeholder)
            elif option == 2:
                display_orders(cursor)
            elif option == 3:
                search_orders(cursor, placeholder)
            elif option == 4:
                update_order(conn, cursor, placeholder)
            elif option == 5:
                delete_order(conn, cursor, placeholder)
            elif option == 6:
                print("Exiting application")
                break
            else:
                print("Invalid choice")

    except Exception as e:
        conn.rollback()
        print("Database Error:", e)

    finally:
        cursor.close()
        conn.close()
        print("Database connection closed")


main()
