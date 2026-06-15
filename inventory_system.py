import sqlite3

def setup_database():
    conn = sqlite3.connect('database/supermarket.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS Suppliers (SupplierID INTEGER PRIMARY KEY AUTOINCREMENT, Name TEXT NOT NULL, Contact TEXT, Phone TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS Products (ProductID INTEGER PRIMARY KEY AUTOINCREMENT, Name TEXT NOT NULL, Category TEXT, Price REAL, StockQuantity INTEGER, SupplierID INTEGER, FOREIGN KEY (SupplierID) REFERENCES Suppliers(SupplierID))''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS Employees (EmployeeID INTEGER PRIMARY KEY AUTOINCREMENT, FirstName TEXT, LastName TEXT, Role TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS Transactions (TransactionID INTEGER PRIMARY KEY AUTOINCREMENT, EmployeeID INTEGER, TransactionDate DATETIME DEFAULT CURRENT_TIMESTAMP, TotalAmount REAL, FOREIGN KEY (EmployeeID) REFERENCES Employees(EmployeeID))''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS Transaction_Items (ItemID INTEGER PRIMARY KEY AUTOINCREMENT, TransactionID INTEGER, ProductID INTEGER, Quantity INTEGER, FOREIGN KEY (TransactionID) REFERENCES Transactions(TransactionID), FOREIGN KEY (ProductID) REFERENCES Products(ProductID))''')
    conn.commit()
    conn.close()

def add_sample_data():
    conn = sqlite3.connect('database/supermarket.db')
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM Suppliers")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO Suppliers (Name, Contact, Phone) VALUES ('Fresh Farms Ltd', 'John Doe', '555-0199')")
        cursor.execute("INSERT INTO Products (Name, Category, Price, StockQuantity, SupplierID) VALUES ('Organic Milk', 'Dairy', 3.99, 50, 1)")
        cursor.execute("INSERT INTO Employees (FirstName, LastName, Role) VALUES ('Joyal', 'V', 'Manager')")
        cursor.execute("INSERT INTO Employees (FirstName, LastName, Role) VALUES ('Sunil', 'Shrihari K S', 'Cashier')")
        conn.commit()
    conn.close()

def process_sale(employee_id, product_id, quantity_sold):
    conn = sqlite3.connect('database/supermarket.db')
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT Price, StockQuantity, Name FROM Products WHERE ProductID = ?", (product_id,))
        product = cursor.fetchone()
        if not product:
            print(f"❌ Error: Product ID {product_id} not found.")
            return
        price, current_stock, product_name = product
        if current_stock < quantity_sold:
            print(f"❌ Stock Out: Only {current_stock} units of '{product_name}' left.")
            return
        total_amount = price * quantity_sold
        cursor.execute("INSERT INTO Transactions (EmployeeID, TotalAmount) VALUES (?, ?)", (employee_id, total_amount))
        transaction_id = cursor.lastrowid 
        cursor.execute("INSERT INTO Transaction_Items (TransactionID, ProductID, Quantity) VALUES (?, ?, ?)", (transaction_id, product_id, quantity_sold))
        cursor.execute("UPDATE Products SET StockQuantity = StockQuantity - ? WHERE ProductID = ?", (quantity_sold, product_id))
        conn.commit()
        print(f"✅ Sale Complete! Sold {quantity_sold}x '{product_name}' (${total_amount:.2f}).")
    except sqlite3.Error as e:
        conn.rollback()
        print(f"❌ Database error: {e}")
    finally:
        conn.close()

def main_menu():
    while True:
        print("\n" + "="*30)
        print("🏪 SUPERMARKET DBMS DASHBOARD 🏪")
        print("="*30)
        print("1. View Current Inventory Status")
        print("2. Process a New Customer Sale")
        print("3. View Recent Transactions")
        print("4. Exit System")
        print("="*30)
        choice = input("Select an option (1-4): ").strip()
        if choice == '1':
            conn = sqlite3.connect('database/supermarket.db')
            cursor = conn.cursor()
            cursor.execute("SELECT ProductID, Name, Category, Price, StockQuantity FROM Products")
            print("\n📋 CURRENT INVENTORY REPORT:")
            print(f"{'ID':<5}{'Product Name':<20}{'Category':<15}{'Price':<10}{'Stock Left'}")
            print("-" * 60)
            for row in cursor.fetchall():
                print(f"{row[0]:<5}{row[1]:<20}{row[2]:<15}${row[3]:<9.2f}{row[4]}")
            conn.close()
        elif choice == '2':
            print("\n🛒 NEW TRANSACTION:")
            try:
                emp_id = int(input("Enter Cashier Employee ID (e.g., 2): "))
                prod_id = int(input("Enter Product ID to sell (e.g., 1): "))
                qty = int(input("Enter Quantity to purchase: "))
                process_sale(emp_id, prod_id, qty)
            except ValueError:
                print("❌ Invalid input!")
        elif choice == '3':
            conn = sqlite3.connect('database/supermarket.db')
            cursor = conn.cursor()
            cursor.execute('SELECT T.TransactionID, E.FirstName, T.TransactionDate, T.TotalAmount FROM Transactions T JOIN Employees E ON T.EmployeeID = E.EmployeeID ORDER BY T.TransactionID DESC')
            print("\n🧾 TRANSACTION LOGS:")
            print(f"{'TX_ID':<7}{'Cashier':<12}{'Date/Time':<25}{'Total Bill'}")
            print("-" * 55)
            for row in cursor.fetchall():
                print(f"{row[0]:<7}{row[1]:<12}{row[2]:<25}${row[3]:.2f}")
            conn.close()
        elif choice == '4':
            print("\n👋 Exiting system. Goodbye!")
            break
        else:
            print("❌ Invalid option. Please pick a number from 1 to 4.")

if __name__ == '__main__':
    setup_database()
    add_sample_data()
    main_menu()
