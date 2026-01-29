"""
Synthetic SQLite database generator for testing data quality checks.
Creates diverse tables with various data types and normalization issues.
"""

import sqlite3
import random
from datetime import datetime, timedelta
from typing import List, Tuple


def generate_phone_number(valid: bool = True) -> str:
    """Generate a phone number (valid or invalid)."""
    if valid:
        return f"{random.randint(100, 999)}-{random.randint(100, 999)}-{random.randint(1000, 9999)}"
    else:
        # Invalid formats
        invalid_formats = [
            f"{random.randint(10, 99)}-{random.randint(100, 999)}",  # Too short
            f"{random.randint(1000, 9999)}-{random.randint(100, 999)}-{random.randint(100, 999)}",  # Wrong format
            "abc-def-ghij",  # Non-numeric
            "",  # Empty
        ]
        return random.choice(invalid_formats)


def generate_email(valid: bool = True) -> str:
    """Generate an email address (valid or invalid)."""
    domains = ["example.com", "test.org", "demo.net", "sample.io"]
    names = ["john", "jane", "bob", "alice", "charlie", "diana"]
    
    if valid:
        return f"{random.choice(names)}{random.randint(1, 999)}@{random.choice(domains)}"
    else:
        # Invalid formats
        invalid_formats = [
            f"{random.choice(names)}@{random.choice(domains)}.invalid",  # Invalid domain
            f"@{random.choice(domains)}",  # Missing local part
            f"{random.choice(names)}@",  # Missing domain
            "notanemail",  # No @ symbol
            "",  # Empty
        ]
        return random.choice(invalid_formats)


def generate_date(valid: bool = True) -> str:
    """Generate a date string (valid or invalid)."""
    if valid:
        start_date = datetime(2020, 1, 1)
        end_date = datetime(2024, 12, 31)
        random_date = start_date + timedelta(days=random.randint(0, (end_date - start_date).days))
        return random_date.strftime("%Y-%m-%d")
    else:
        # Invalid formats
        invalid_formats = [
            "2024-13-45",  # Invalid month/day
            "24-01-01",  # Wrong format
            "January 1, 2024",  # Wrong format
            "2024/01/01",  # Wrong separator
            "",  # Empty
        ]
        return random.choice(invalid_formats)


def create_database(db_path: str):
    """Create a synthetic SQLite database with diverse tables and data."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Drop tables if they exist
    cursor.execute("DROP TABLE IF EXISTS order_items")
    cursor.execute("DROP TABLE IF EXISTS orders")
    cursor.execute("DROP TABLE IF EXISTS customers")
    cursor.execute("DROP TABLE IF EXISTS products")
    cursor.execute("DROP TABLE IF EXISTS employees")
    cursor.execute("DROP TABLE IF EXISTS departments")
    
    # Create customers table (with quality issues)
    cursor.execute("""
        CREATE TABLE customers (
            id INTEGER PRIMARY KEY,
            name TEXT,
            email TEXT,
            phone TEXT,
            age INTEGER,
            registration_date TEXT
        )
    """)
    
    # Insert customers with mixed valid/invalid data
    customers_data = []
    for i in range(1, 101):
        customers_data.append((
            i,
            f"Customer {i}",
            generate_email(valid=(i % 3 != 0)),  # Some invalid emails
            generate_phone_number(valid=(i % 4 != 0)),  # Some invalid phones
            random.randint(15, 100) if i % 10 != 0 else None,  # Some null ages
            generate_date(valid=(i % 5 != 0)) if i % 20 != 0 else None  # Some invalid/null dates
        ))
    
    cursor.executemany("""
        INSERT INTO customers (id, name, email, phone, age, registration_date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, customers_data)
    
    # Create products table (with partial dependency issues for 2NF)
    cursor.execute("""
        CREATE TABLE products (
            product_id INTEGER,
            supplier_id INTEGER,
            name TEXT,
            category TEXT,
            price REAL,
            supplier_name TEXT,
            PRIMARY KEY (product_id, supplier_id)
        )
    """)
    
    # Insert products (violates 2NF: supplier_name depends only on supplier_id)
    suppliers = ["Acme Corp", "Tech Supplies", "Global Goods", "Local Vendor"]
    categories = ["Electronics", "Clothing", "Food", "Books"]
    products_data = []
    for i in range(1, 51):
        supplier_id = (i % 4) + 1
        products_data.append((
            i,
            supplier_id,
            f"Product {i}",
            random.choice(categories),
            round(random.uniform(10.0, 500.0), 2),
            suppliers[supplier_id - 1]  # Partial dependency
        ))
    
    cursor.executemany("""
        INSERT INTO products (product_id, supplier_id, name, category, price, supplier_name)
        VALUES (?, ?, ?, ?, ?, ?)
    """, products_data)
    
    # Create orders table
    cursor.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            price REAL,
            order_date TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    """)
    
    # Insert orders
    orders_data = []
    for i in range(1, 201):
        orders_data.append((
            i,
            random.randint(1, 100),
            random.randint(1, 50),
            random.randint(1, 10),
            round(random.uniform(10.0, 500.0), 2),
            generate_date(valid=(i % 7 != 0)) if i % 15 != 0 else None
        ))
    
    cursor.executemany("""
        INSERT INTO orders (order_id, customer_id, product_id, quantity, price, order_date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, orders_data)
    
    # Create departments table
    cursor.execute("""
        CREATE TABLE departments (
            department_id INTEGER PRIMARY KEY,
            name TEXT,
            location TEXT
        )
    """)
    
    departments_data = [
        (1, "Sales", "New York"),
        (2, "Engineering", "San Francisco"),
        (3, "Marketing", "Chicago"),
        (4, "HR", "Boston"),
    ]
    cursor.executemany("""
        INSERT INTO departments (department_id, name, location)
        VALUES (?, ?, ?)
    """, departments_data)
    
    # Create employees table (with transitive dependency for 3NF)
    cursor.execute("""
        CREATE TABLE employees (
            emp_id INTEGER PRIMARY KEY,
            name TEXT,
            department_id INTEGER,
            manager_id INTEGER,
            salary REAL,
            department_name TEXT,
            department_location TEXT,
            FOREIGN KEY (department_id) REFERENCES departments(department_id)
        )
    """)
    
    # Insert employees (violates 3NF: department_name and location depend on department_id, not emp_id)
    employees_data = []
    manager_ids = [None] + list(range(1, 21))  # First employee has no manager
    for i in range(1, 51):
        dept_id = (i % 4) + 1
        dept = departments_data[dept_id - 1]
        employees_data.append((
            i,
            f"Employee {i}",
            dept_id,
            random.choice(manager_ids) if i > 1 else None,
            round(random.uniform(40000.0, 150000.0), 2),
            dept[1],  # Transitive dependency
            dept[2]   # Transitive dependency
        ))
    
    cursor.executemany("""
        INSERT INTO employees (emp_id, name, department_id, manager_id, salary, department_name, department_location)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, employees_data)
    
    # Create a table with repeating groups (violates 1NF)
    cursor.execute("""
        CREATE TABLE order_items (
            order_id INTEGER,
            items TEXT,  -- Comma-separated list (violates 1NF)
            total_amount REAL,
            PRIMARY KEY (order_id)
        )
    """)
    
    # Insert order_items with repeating groups
    order_items_data = []
    for i in range(1, 31):
        items = ",".join([f"Item{j}" for j in range(1, random.randint(2, 5))])
        order_items_data.append((
            i,
            items,  # Repeating group
            round(random.uniform(50.0, 1000.0), 2)
        ))
    
    cursor.executemany("""
        INSERT INTO order_items (order_id, items, total_amount)
        VALUES (?, ?, ?)
    """, order_items_data)
    
    conn.commit()
    conn.close()
    print(f"Database created successfully at {db_path}")


if __name__ == "__main__":
    create_database("test_database.db")
