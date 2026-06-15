import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Supermarket Enterprise OS", page_icon="🛍️", layout="wide")
DB_PATH = 'database/supermarket.db'

def get_db_connection():
    return sqlite3.connect(DB_PATH)

# --- Authentication & Session Gating ---
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'login_attempts' not in st.session_state:
    st.session_state['login_attempts'] = 0
if 'auth_mode' not in st.session_state:
    st.session_state['auth_mode'] = 'Login'

# Hardcoded fallback user store (username: password)
_FALLBACK_USERS = {
    'admin': 'admin',
    'manager': 'manager',
    'cashier': 'cashier'
}

def verify_credentials(username: str, password: str) -> bool:
    """Verify credentials against `Users` table first, then fallback to hardcoded users.

    Passwords are stored/compared in plaintext for this demo. Replace with hashed comparisons for production.
    """
    username = (username or "").strip()
    password = (password or "")
    if not username or not password:
        return False

    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT Password FROM Users WHERE Username = ?", (username,))
        row = cur.fetchone()
        conn.close()
        if row and row[0] == password:
            return True
    except Exception:
        pass

    return _FALLBACK_USERS.get(username) == password

# Ensure Users table exists
try:
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS Users (
            Username TEXT PRIMARY KEY,
            Password TEXT
        )
    """)
    conn.commit()
    conn.close()
except Exception as e:
    st.error(f"Database initialization error: {e}")
    st.stop()

# If not authenticated show centered login/register form and stop further rendering
if not st.session_state.get('logged_in'):
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div style="background-color:#0b1220; padding:20px; border-radius:10px; margin-top:40px;">
            <h2 style="color:#f8fafc; margin:0; font-weight:700;">Welcome to Supermarket Enterprise OS</h2>
            <p style="color:#94a3b8; margin:6px 0 12px 0;">Sign in or register to access the management console.</p>
        </div>
        """, unsafe_allow_html=True)

        mode = st.radio('Mode', ['Login', 'Register'], index=0 if st.session_state['auth_mode'] == 'Login' else 1)
        st.session_state['auth_mode'] = mode

        if mode == 'Login':
            with st.form('login_form'):
                username = st.text_input('Username (Email)')
                password = st.text_input('Password', type='password')
                submitted = st.form_submit_button('Sign In')
                if submitted:
                    if verify_credentials(username, password):
                        st.session_state['logged_in'] = True
                        st.session_state['username'] = username
                        st.session_state['login_attempts'] = 0
                        st.rerun()
                    else:
                        st.session_state['login_attempts'] += 1
                        st.error('Login failed: invalid username or password.')

        else:
            with st.form('register_form'):
                new_username = st.text_input('Username (Email)')
                new_password = st.text_input('Password', type='password')
                confirm_password = st.text_input('Confirm Password', type='password')
                registered = st.form_submit_button('Register')
                if registered:
                    new_username = (new_username or '').strip()
                    if not new_username or '@' not in new_username or '.' not in new_username.split('@')[-1]:
                        st.error('Please enter a valid email address.')
                    elif not new_password:
                        st.error('Password cannot be empty.')
                    elif new_password != confirm_password:
                        st.error('Passwords do not match.')
                    else:
                        try:
                            conn = get_db_connection()
                            cur = conn.cursor()
                            cur.execute('SELECT 1 FROM Users WHERE Username = ?', (new_username,))
                            if cur.fetchone():
                                st.error('User already exists. Please sign in or choose a different email.')
                            else:
                                # NOTE: plaintext storage is used here for demo purposes only.
                                # Replace this with bcrypt/hashlib password hashing in production.
                                cur.execute('INSERT INTO Users (Username, Password) VALUES (?, ?)', (new_username, new_password))
                                conn.commit()
                                st.success('Registration successful. Please switch to Login and sign in.')
                                st.session_state['auth_mode'] = 'Login'
                                st.experimental_rerun()
                            conn.close()
                        except Exception as e:
                            st.error(f'Database error during registration: {e}')

    st.stop()

# If authenticated, show Logout and main UI
if st.session_state.get('logged_in'):
    if st.sidebar.button('Logout'):
        st.session_state['logged_in'] = False
        st.experimental_rerun()

    # Professional Styled Navigation Header (Solo Project Edition)
    st.markdown("""
        <div style="background-color:#0f172a; padding:25px; border-radius:12px; margin-bottom:25px; border-left: 8px solid #3b82f6;">
            <h1 style="color:#f8fafc; margin:0; font-size:28px; font-weight:700;">🏪 Supermarket Enterprise</h1>
            <p style="color:#94a3b8; margin:5px 0 0 0; font-size:14px;">Integrated Relational DBMS Workspace with Multi-Item Checkout Chambers and Analytics Engines.</p>
        </div>
    """, unsafe_allow_html=True)

    # Sidebar System Navigation Links
    st.sidebar.markdown("### 🏢 Core Enterprise Modules")
    menu = [
        "📊 Live Asset Metrics", 
        "🛒 Multi-Item Smart POS", 
        "🔮 AI Predictive Analytics",
        "🧾 Ledger Audit Trails", 
        "⚙️ System Administration"
    ]
    choice = st.sidebar.radio("Select Active Console", menu)

    # 1. LIVE ASSET METRICS
    if choice == "📊 Live Asset Metrics":
        st.subheader("📦 Real-time Warehouse Inventory Monitoring")
        conn = get_db_connection()
        df = pd.read_sql_query("SELECT ProductID, Name, Category, Price, StockQuantity FROM Products", conn)
        conn.close()
        
        if not df.empty:
            df['Total Capital Locked'] = df['Price'] * df['StockQuantity']
            
            # Micro KPIs Grid
            kpi1, kpi2, kpi3 = st.columns(3)
            with kpi1:
                st.metric("Total Warehouse Storage Load", f"{df['StockQuantity'].sum():,} Units")
            with kpi2:
                st.metric("Liquid Capital Inventory Valuation", f"${df['Total Capital Locked'].sum():,.2f}")
            with kpi3:
                st.metric("Monitored Product Line SKUs", f"{len(df)} Active Rows")
                
            st.markdown("---")
            st.markdown("### 🏬 Central Stock Catalog Ledger")
            st.dataframe(df.style.format({"Price": "${:.2f}", "Total Capital Locked": "${:.2f}"}), use_container_width=True, hide_index=True)
            
            # Gauge indicators
            low_stock_cfg = st.slider("Set Dynamic Warning Alert Threshold (Units)", 5, 50, 15)
            risk_df = df[df['StockQuantity'] <= low_stock_cfg]
            if not risk_df.empty:
                st.error(f"⚠️ Supply Chain Risk Exception: {len(risk_df)} items have fallen below safety threshold limits ({low_stock_cfg} units)!")
                st.dataframe(risk_df[['ProductID', 'Name', 'StockQuantity']], use_container_width=True, hide_index=True)
        else:
            st.info("System Notification: Central warehouse data clusters are currently empty.")

    # 2. MULTI-ITEM SMART POS
    elif choice == "🛒 Multi-Item Smart POS":
        st.subheader("🛍️ Intelligent Multi-Item Checkout Chambers")
        
        conn = get_db_connection()
        prods_df = pd.read_sql_query("SELECT ProductID, Name, Price, StockQuantity FROM Products WHERE StockQuantity > 0", conn)
        emps_df = pd.read_sql_query("SELECT EmployeeID, FirstName || ' ' || LastName AS FullName FROM Employees", conn)
        conn.close()
        
        if prods_df.empty or emps_df.empty:
            st.warning("Operational Halt: Please verify that active employee records and item stock quantities are registered in System Administration.")
        else:
            emp_options = {row['FullName']: row['EmployeeID'] for _, row in emps_df.iterrows()}
            prod_options = {f"{row['Name']} (${row['Price']:.2f}) [Avail: {row['StockQuantity']}]": row for _, row in prods_df.iterrows()}
            
            col_ui, col_cart = st.columns([1, 1])
            
            with col_ui:
                st.markdown("#### ➕ Add Basket Elements")
                selected_cashier = st.selectbox("Assign Terminal Processing Cashier", list(emp_options.keys()))
                selected_prod_label = st.selectbox("Select Target Consumer Goods Line", list(prod_options.keys()))
                
                chosen_product = prod_options[selected_prod_label]
                max_alloc = int(chosen_product['StockQuantity'])
                
                item_qty = st.number_input("Desired Customer Purchase Volume", min_value=1, max_value=max_alloc, step=1, value=1)
                
                # Initialize Session State for Shopping Cart if not present
                if 'shopping_cart' not in st.session_state:
                    st.session_state.shopping_cart = []
                    
                if st.button("Append Item to Active Session Basket", use_container_width=True):
                    existing_match = next((item for item in st.session_state.shopping_cart if item['id'] == chosen_product['ProductID']), None)
                    if existing_match:
                        if existing_match['qty'] + item_qty > max_alloc:
                            st.error("Error: Combined basket volumes surpass real stock ceilings!")
                        else:
                            existing_match['qty'] += item_qty
                            st.success("Basket Updated: Merged quantity counts!")
                    else:
                        st.session_state.shopping_cart.append({
                            'id': int(chosen_product['ProductID']),
                            'name': chosen_product['Name'],
                            'price': float(chosen_product['Price']),
                            'qty': item_qty
                        })
                        st.success(f"Appended '{chosen_product['Name']}' to current basket line.")
                    st.rerun()

            with col_cart:
                st.markdown("#### 🛒 Live Active Customer Shopping Cart")
                if 'shopping_cart' not in st.session_state or not st.session_state.shopping_cart:
                    st.info("Shopping basket is empty. Add item profiles from the selector window to process transactions.")
                else:
                    cart_df = pd.DataFrame(st.session_state.shopping_cart)
                    cart_df['Subtotal ($)'] = cart_df['price'] * cart_df['qty']
                    st.dataframe(cart_df[['name', 'price', 'qty', 'Subtotal ($)']], use_container_width=True, hide_index=True)
                    
                    net_bill = cart_df['Subtotal ($)'].sum()
                    tax_rate = 0.05
                    calculated_tax = net_bill * tax_rate
                    gross_payable = net_bill + calculated_tax
                    
                    st.markdown(f"**Net Bill Summary:** ${net_bill:.2f}")
                    st.markdown(f"**Government VAT Surcharge (5%):** ${calculated_tax:.2f}")
                    st.markdown(f"### **Total Settled Payable: ${gross_payable:.2f}**")
                    
                    c_btn1, c_btn2 = st.columns(2)
                    with c_btn1:
                        if st.button("🗑️ Empty Basket Lines", use_container_width=True):
                            st.session_state.shopping_cart = []
                            st.rerun()
                    with c_btn2:
                        if st.button("🚀 Finalize & Authorize Invoice", type="primary", use_container_width=True):
                            conn = get_db_connection()
                            cursor = conn.cursor()
                            try:
                                cashier_id = emp_options[selected_cashier]
                                cursor.execute("INSERT INTO Transactions (EmployeeID, TotalAmount) VALUES (?, ?)", (cashier_id, gross_payable))
                                new_invoice_id = cursor.lastrowid
                                
                                for item in st.session_state.shopping_cart:
                                    cursor.execute("INSERT INTO Transaction_Items (TransactionID, ProductID, Quantity) VALUES (?, ?, ?)", 
                                                   (new_invoice_id, item['id'], item['qty']))
                                    cursor.execute("UPDATE Products SET StockQuantity = StockQuantity - ? WHERE ProductID = ?", 
                                                   (item['qty'], item['id']))
                                
                                conn.commit()
                                st.success(f"🎉 Secure Transaction Committed! Invoice #{new_invoice_id} logged.")
                                st.session_state.shopping_cart = []
                                st.rerun()
                            except Exception as e:
                                conn.rollback()
                                st.error(f"Critical DBMS Transaction Rollback Triggered: {e}")
                            finally:
                                conn.close()

    # 3. AI PREDICTIVE ANALYTICS
    elif choice == "🔮 AI Predictive Analytics":
        st.subheader("🔮 Intelligent Demand Velocity & Depletion Forecasts")
        st.markdown("This optimization engine evaluates your active transaction history to measure inventory exhaustion velocity trends.")
        
        conn = get_db_connection()
        query = """
            SELECT TI.ProductID, P.Name, P.StockQuantity, SUM(TI.Quantity) as TotalUnitsSold,
                   COUNT(DISTINCT T.TransactionID) as TotalSalesEvents
            FROM Transaction_Items TI
            JOIN Transactions T ON TI.TransactionID = T.TransactionID
            JOIN Products P ON TI.ProductID = P.ProductID
            GROUP BY TI.ProductID
        """
        analysis_df = pd.read_sql_query(query, conn)
        conn.close()
        
        if analysis_df.empty:
            st.info("Insufficient Data Trace: Process system sales transactions inside the 'Smart POS' module to seed analytics maps.")
        else:
            analysis_df['Sales Velocity (Units/Order)'] = (analysis_df['TotalUnitsSold'] / analysis_df['TotalSalesEvents']).round(2)
            analysis_df['Estimated Runways Remain (Days)'] = (analysis_df['StockQuantity'] / analysis_df['Sales Velocity (Units/Order)']).round(1)
            
            st.dataframe(analysis_df, use_container_width=True, hide_index=True)
            
            st.markdown("### 🚨 High Risk Automation Logistics Reorder Warnings")
            risk_items = analysis_df[analysis_df['Estimated Runways Remain (Days)'] <= 5.0]
            if not risk_items.empty:
                for _, row in risk_items.iterrows():
                    st.warning(f"**Supply Chain Action Required:** Product variant **'{row['Name']}'** is processing high volume patterns. Current reserves will break inside an estimated **{row['Estimated Runways Remain (Days)']} Days**! Issue Supplier Restock Order immediately.")
            else:
                st.success("Logistical Analysis Clear: All active operational assets maintain warehouse runway health buffers above critical thresholds (>5 Days).")

    # 4. LEDGER AUDIT TRAILS
    elif choice == "🧾 Ledger Audit Trails":
        st.subheader("📜 System Financial Balance Audits")
        conn = get_db_connection()
        query = """
            SELECT T.TransactionID as 'Receipt Token ID', 
                   E.FirstName || ' ' || E.LastName AS 'Terminal Staff Operator', 
                   T.TransactionDate as 'System Clock Signature', 
                   T.TotalAmount as 'Gross Billing Amount ($)'
            FROM Transactions T 
            JOIN Employees E ON T.EmployeeID = E.EmployeeID
            ORDER BY T.TransactionID DESC
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        if not df.empty:
            col_m1, col_m2 = st.columns([3, 1])
            with col_m1:
                st.metric(label="Cumulative Gross Vault Revenue Ledger", value=f"${df['Gross Billing Amount ($)'].sum():,.2f}", delta=f"{len(df)} Database Transactions Handled")
            with col_m2:
                st.download_button(label="📥 Export Ledger Logs (CSV)", data=df.to_csv(index=False).encode('utf-8'), file_name="enterprise_audit_log.csv", mime="text/csv", use_container_width=True)
                
            st.dataframe(df.style.format({"Gross Billing Amount ($)": "${:.2f}"}), use_container_width=True, hide_index=True)
        else:
            st.info("System Logs Empty: No customer transaction events recorded into memory channels yet.")

    # 5. SYSTEM ADMINISTRATION
    elif choice == "⚙️ System Administration":
        st.subheader("⚙️ Central Schema Asset Registration Chambers")
        tab1, tab2, tab3 = st.tabs(["🆕 Asset Production Onboarding", "👤 Staff Profiles", "📦 Vendor Supply Replenishments"])
        
        with tab1:
            with st.form("prod_form_v2"):
                p_name = st.text_input("New Item Label Identifier")
                category = st.selectbox("Target Sector Category Grouping", ["Dairy", "Bakery", "Produce", "Meat", "Beverages", "Snacks"])
                price = st.number_input("Retail Market Price Rate ($)", min_value=0.01, step=0.01, value=1.99)
                stock = st.number_input("Initial Starting Stock Balance Volume", min_value=1, step=1, value=100)
                sup_id = st.number_input("Associated Supplier Profile Foreign Key Identifier", min_value=1, step=1, value=1)
                
                if st.form_submit_button("Commit Asset Variant Entry"):
                    if p_name.strip():
                        conn = get_db_connection()
                        cursor = conn.cursor()
                        try:
                            cursor.execute("INSERT INTO Products (Name, Category, Price, StockQuantity, SupplierID) VALUES (?, ?, ?, ?, ?)", (p_name.strip(), category, price, stock, sup_id))
                            conn.commit()
                            st.success(f"Asset Registered: Successfully committed tracking profile for '{p_name}'!")
                        except Exception as e:
                            st.error(f"DBMS Write Exception: {e}")
                        finally:
                            conn.close()
                    else:
                        st.error("Validation Halt: Product descriptor strings cannot be empty.")

        with tab2:
            with st.form("emp_form_v2"):
                f_name = st.text_input("First Name")
                l_name = st.text_input("Last Name")
                role = st.selectbox("Assign System Authorization Permissions Matrix Role", ["Cashier", "Manager", "Admin"])
                
                if st.form_submit_button("Write Staff Profile"):
                    if f_name.strip() and l_name.strip():
                        conn = get_db_connection()
                        cursor = conn.cursor()
                        try:
                            cursor.execute("INSERT INTO Employees (FirstName, LastName, Role) VALUES (?, ?, ?)", (f_name.strip(), l_name.strip(), role))
                            conn.commit()
                            st.success(f"Credentials Verified: Security schema mappings adjusted for Employee '{f_name} {l_name}' as {role}.")
                        except Exception as e:
                            st.error(f"DBMS Write Exception: {e}")
                        finally:
                            conn.close()
                    else:
                        st.error("Validation Halt: Profile attributes require valid inputs.")

        with tab3:
            st.markdown("#### 🏢 Inbound Logistical Supply Chains Replenishment Module")
            conn = get_db_connection()
            df_prods = pd.read_sql_query("SELECT ProductID, Name, StockQuantity FROM Products", conn)
            conn.close()
            
            if not df_prods.empty:
                prod_options = {f"SKU Token #{row['ProductID']} - {row['Name']} (Current Balance: {row['StockQuantity']} Left)": row['ProductID'] for _, row in df_prods.iterrows()}
                selected_option = st.selectbox("Target Pipeline Product Selection Menu", list(prod_options.keys()))
                target_id = prod_options[selected_option]
                
                added_qty = st.number_input("Inbound Supply Chain Batch Inflow Count", min_value=1, step=1, value=50)
                
                if st.button("Approve Logistical Entry & Alter Stock Table", type="primary"):
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    try:
                        cursor.execute("UPDATE Products SET StockQuantity = StockQuantity + ? WHERE ProductID = ?", (added_qty, target_id))
                        conn.commit()
                        st.success("Logistical Clearance Success: Inbound supply batch balances compiled.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Pipeline write fault exception: {e}")
                    finally:
                        conn.close()
            else:
                st.info("Replenishment Error Context: Active product matrix tables contain zero items.")

