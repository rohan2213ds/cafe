import os
import csv
import io
from flask import Flask, render_template, request, redirect, url_for, session, Response, jsonify
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = 'super_secret_coffee_key'

# --- DATABASE CONNECTION ---
def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            database='coffee_shop_db',
            user='root',
            password=''
        )
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Error while connecting to MySQL: {e}")
        return None

# --- AUTHENTICATION ROUTES ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session['loggedin'] = True
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('index'))
        else:
            return render_template('login.html', msg='Incorrect username or password!')
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])
        role = request.form['role']

        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                (username, password, role)
            )
            conn.commit()
            return redirect(url_for('login'))
        except Exception:
            return "Error: That username already exists!"
        finally:
            cursor.close()
            conn.close()
    return render_template('register.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# --- DASHBOARD ---
@app.route('/')
def index():
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    conn   = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Total revenue & orders
    cursor.execute("SELECT SUM(total_amount) as total_revenue FROM sales")
    r = cursor.fetchone()
    total_revenue = r['total_revenue'] if r['total_revenue'] else 0

    cursor.execute("SELECT COUNT(*) as total_orders FROM sales")
    total_orders = cursor.fetchone()['total_orders']

    # Total inventory items
    cursor.execute("SELECT COUNT(*) as total_items FROM inventory")
    total_items = cursor.fetchone()['total_items']

    # Recent sales (last 6)
    cursor.execute("SELECT * FROM sales ORDER BY sale_date DESC LIMIT 6")
    recent_sales = cursor.fetchall()

    # Low stock items (stock <= 5)
    cursor.execute("SELECT * FROM inventory WHERE stock_quantity <= 5 ORDER BY stock_quantity ASC LIMIT 6")
    low_stock_items = cursor.fetchall()

    # Top customers
    try:
        cursor.execute("SELECT * FROM customers ORDER BY loyalty_points DESC LIMIT 5")
        top_customers = cursor.fetchall()
        cursor.execute("SELECT COUNT(*) as total FROM customers")
        total_customers = cursor.fetchone()['total']
    except Exception:
        top_customers   = []
        total_customers = 0

    cursor.close()
    conn.close()

    return render_template('index.html',
        username=session['username'],
        total_revenue=total_revenue,
        total_orders=total_orders,
        total_items=total_items,
        total_customers=total_customers,
        recent_sales=recent_sales,
        low_stock_items=low_stock_items,
        top_customers=top_customers
    )


# --- INVENTORY ---
@app.route('/inventory', methods=['GET', 'POST'])
def inventory():
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        item_name      = request.form['item_name']
        category       = request.form['category']
        price          = request.form['price']
        stock_quantity = int(request.form['stock_quantity'])
        reorder_level  = int(request.form.get('reorder_level', 5))
        rack_location  = request.form.get('rack_location', 'Main Storefront')

        image_url = 'https://cdn-icons-png.flaticon.com/512/3054/3054889.png'

        if 'image_file' in request.files:
            file = request.files['image_file']
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                if not os.path.exists('static/uploads'):
                    os.makedirs('static/uploads')
                save_path = os.path.join('static/uploads', filename)
                file.save(save_path)
                image_url = '/' + save_path.replace('\\', '/')

        cursor.execute("SELECT * FROM inventory WHERE item_name = %s", (item_name,))
        existing_item = cursor.fetchone()

        if existing_item:
            if 'image_file' not in request.files or request.files['image_file'].filename == '':
                image_url = existing_item['image_url']
            cursor.execute("""
                UPDATE inventory
                SET stock_quantity = stock_quantity + %s, price = %s, category = %s,
                    image_url = %s, reorder_level = %s, rack_location = %s
                WHERE id = %s
            """, (stock_quantity, price, category, image_url,
                  reorder_level, rack_location, existing_item['id']))
        else:
            cursor.execute("""
                INSERT INTO inventory (item_name, category, price, stock_quantity, image_url, reorder_level, rack_location)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (item_name, category, price, stock_quantity, image_url, reorder_level, rack_location))

        conn.commit()
        cursor.close()
        conn.close()
        return redirect(url_for('inventory'))

    cursor.execute("SELECT * FROM inventory ORDER BY id DESC")
    items = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('inventory.html', items=items)


@app.route('/adjust_stock/<int:item_id>/<action>', methods=['POST'])
def adjust_stock(item_id, action):
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    cursor = conn.cursor()
    if action == 'add':
        cursor.execute(
            "UPDATE inventory SET stock_quantity = stock_quantity + 1 WHERE id = %s", (item_id,))
    elif action == 'remove':
        cursor.execute(
            "UPDATE inventory SET stock_quantity = GREATEST(stock_quantity - 1, 0) WHERE id = %s", (item_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for('inventory'))


@app.route('/delete_item/<int:item_id>', methods=['POST'])
def delete_item(item_id):
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM inventory WHERE id = %s", (item_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for('inventory'))


# --- PUBLIC STOREFRONT (SHOP) ---
@app.route('/shop', methods=['GET', 'POST'])
def shop():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        total_amount  = 0
        items_summary = []
        cursor.execute("SELECT * FROM inventory")
        all_items = cursor.fetchall()

        for item in all_items:
            qty_key = f"qty_{item['id']}"
            if qty_key in request.form:
                ordered_qty = int(request.form[qty_key])
                if ordered_qty > 0:
                    total_amount += ordered_qty * item['price']
                    items_summary.append(f"{ordered_qty}x {item['item_name']}")
                    cursor.execute(
                        "UPDATE inventory SET stock_quantity = GREATEST(stock_quantity - %s, 0) WHERE id = %s",
                        (ordered_qty, item['id'])
                    )

        if total_amount > 0:
            summary_text = ", ".join(items_summary)
            cursor.execute(
                "INSERT INTO sales (items_summary, total_amount, status) VALUES (%s, %s, 'Pending')",
                (summary_text, total_amount)
            )
            conn.commit()

        cursor.close()
        conn.close()
        return redirect(url_for('shop'))

    cursor.execute("SELECT * FROM inventory WHERE stock_quantity > 0 ORDER BY id DESC")
    items = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('shop.html', items=items)


# --- KITCHEN DISPLAY SYSTEM ---
@app.route('/kds')
def kds():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM sales WHERE status = 'Pending' ORDER BY sale_date ASC")
    pending_orders = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('kds.html', orders=pending_orders)


@app.route('/complete_order/<int:order_id>', methods=['POST'])
def complete_order(order_id):
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE sales SET status = 'Completed' WHERE id = %s", (order_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for('kds'))


# --- STAFF POS — NEW ORDER ---
@app.route('/order', methods=['GET', 'POST'])
def order():
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        cursor.execute("SELECT * FROM inventory")
        items = cursor.fetchall()

        total_amount  = 0
        order_details = []
        items_summary = []

        for item in items:
            qty_str = request.form.get(f"qty_{item['id']}")
            if qty_str and int(qty_str) > 0:
                qty      = int(qty_str)
                subtotal = qty * item['price']
                total_amount += subtotal
                order_details.append((item['id'], qty, subtotal))
                items_summary.append(f"{qty}x {item['item_name']}")

        # Customer linking (optional)
        customer_id_raw = request.form.get('customer_id', '').strip()
        customer_id = int(customer_id_raw) if customer_id_raw else None

        if total_amount > 0:
            # Insert into orders table (with optional customer)
            try:
                cursor.execute(
                    "INSERT INTO orders (total_amount, customer_id) VALUES (%s, %s)",
                    (total_amount, customer_id)
                )
            except Exception:
                cursor.execute("INSERT INTO orders (total_amount) VALUES (%s)", (total_amount,))
                customer_id = None
            order_id = cursor.lastrowid

            for inv_id, qty, subtotal in order_details:
                cursor.execute(
                    "INSERT INTO order_items (order_id, inventory_id, quantity, subtotal) VALUES (%s, %s, %s, %s)",
                    (order_id, inv_id, qty, subtotal)
                )
                cursor.execute(
                    "UPDATE inventory SET stock_quantity = GREATEST(stock_quantity - %s, 0) WHERE id = %s",
                    (qty, inv_id)
                )

            # Insert into sales — fallback if customer_id column missing
            payment_method = request.form.get('payment_method', 'Cash')
            summary_text   = ", ".join(items_summary)
            try:
                cursor.execute(
                    "INSERT INTO sales (items_summary, total_amount, status, payment_method, customer_id) VALUES (%s, %s, 'Pending', %s, %s)",
                    (summary_text, total_amount, payment_method, customer_id)
                )
            except Exception:
                cursor.execute(
                    "INSERT INTO sales (items_summary, total_amount, status, payment_method) VALUES (%s, %s, 'Pending', %s)",
                    (summary_text, total_amount, payment_method)
                )

            # Award loyalty points — skip if customers table missing
            if customer_id:
                try:
                    points_earned = int(total_amount)
                    cursor.execute(
                        "UPDATE customers SET loyalty_points = loyalty_points + %s, total_spent = total_spent + %s, visit_count = visit_count + 1 WHERE id = %s",
                        (points_earned, total_amount, customer_id)
                    )
                except Exception:
                    pass

            conn.commit()
            cursor.close()
            conn.close()
            return redirect(url_for('receipt', order_id=order_id))

    # GET — show available items
    cursor.execute("SELECT * FROM inventory WHERE stock_quantity > 0")
    available_items = cursor.fetchall()
    categories = sorted(set(item['category'] for item in available_items if item['category']))
    cursor.close()
    conn.close()
    return render_template('order.html', items=available_items, categories=categories)


# --- RECEIPT ---
@app.route('/receipt/<int:order_id>')
def receipt(order_id):
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM orders WHERE id = %s", (order_id,))
    order = cursor.fetchone()

    cursor.execute("""
        SELECT oi.quantity, oi.subtotal, i.item_name
        FROM order_items oi
        JOIN inventory i ON oi.inventory_id = i.id
        WHERE oi.order_id = %s
    """, (order_id,))
    items = cursor.fetchall()

    cursor.close()
    conn.close()

    if not order:
        return redirect(url_for('index'))
    return render_template('receipt.html', order=order, items=items, cashier=session.get('username'))


# --- SALES ANALYTICS ---
@app.route('/sales')
def sales():
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT SUM(total_amount) as total_revenue FROM sales")
    revenue_result = cursor.fetchone()
    total_revenue  = revenue_result['total_revenue'] if revenue_result['total_revenue'] else 0

    cursor.execute("SELECT COUNT(*) as total_orders FROM sales")
    total_orders = cursor.fetchone()['total_orders']

    cursor.execute("SELECT * FROM sales ORDER BY sale_date DESC LIMIT 15")
    recent_sales = cursor.fetchall()

    # Top customers by total spent
    try:
        cursor.execute("SELECT * FROM customers ORDER BY total_spent DESC LIMIT 5")
        top_customers = cursor.fetchall()
    except Exception:
        top_customers = []

    cursor.close()
    conn.close()
    return render_template('sales.html',
        total_revenue=total_revenue,
        total_orders=total_orders,
        recent_sales=recent_sales,
        top_customers=top_customers
    )


# --- CUSTOMER MANAGEMENT ---
@app.route('/customers', methods=['GET', 'POST'])
def customers():
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        name  = request.form['name'].strip()
        phone = request.form['phone'].strip()
        email = request.form.get('email', '').strip()

        try:
            cursor.execute(
                "INSERT INTO customers (name, phone, email) VALUES (%s, %s, %s)",
                (name, phone, email)
            )
            conn.commit()
        except Exception:
            pass   # Duplicate phone — silently ignore
        finally:
            cursor.close()
            conn.close()
        return redirect(url_for('customers'))

    cursor.execute("SELECT * FROM customers ORDER BY loyalty_points DESC")
    all_customers = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) as total FROM customers")
    total_customers = cursor.fetchone()['total']

    cursor.execute("SELECT SUM(total_spent) as revenue FROM customers")
    result = cursor.fetchone()
    total_customer_revenue = result['revenue'] if result['revenue'] else 0

    cursor.close()
    conn.close()
    return render_template('customers.html',
        customers=all_customers,
        total_customers=total_customers,
        total_customer_revenue=total_customer_revenue
    )


@app.route('/delete_customer/<int:customer_id>', methods=['POST'])
def delete_customer(customer_id):
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM customers WHERE id = %s", (customer_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for('customers'))


# --- CUSTOMER LOOKUP API (used by order.html JS) ---
@app.route('/api/customer_lookup')
def customer_lookup():
    if 'loggedin' not in session:
        return jsonify({'found': False, 'error': 'Not logged in'})

    phone = request.args.get('phone', '').strip()
    if not phone:
        return jsonify({'found': False})

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM customers WHERE phone = %s", (phone,))
        customer = cursor.fetchone()
        cursor.close()
        conn.close()

        if customer:
            return jsonify({
                'found':          True,
                'id':             customer['id'],
                'name':           customer['name'],
                'phone':          customer['phone'],
                'loyalty_points': customer['loyalty_points'],
                'visit_count':    customer['visit_count'],
                'total_spent':    float(customer['total_spent'])
            })
        return jsonify({'found': False})

    except Exception as e:
        print(f"Customer lookup error: {e}")
        return jsonify({'found': False, 'error': str(e)}), 500


# --- ADD CUSTOMER API (called from POS order page inline form) ---
@app.route('/api/add_customer', methods=['POST'])
def api_add_customer():
    if 'loggedin' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401

    name  = request.form.get('name', '').strip()
    phone = request.form.get('phone', '').strip()
    email = request.form.get('email', '').strip()

    if not name or not phone:
        return jsonify({'success': False, 'error': 'Name and phone are required.'})

    try:
        conn   = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "INSERT INTO customers (name, phone, email) VALUES (%s, %s, %s)",
            (name, phone, email or None)
        )
        conn.commit()
        new_id = cursor.lastrowid

        # Return the new customer data so JS can auto-link them
        cursor.execute("SELECT * FROM customers WHERE id = %s", (new_id,))
        customer = cursor.fetchone()
        cursor.close()
        conn.close()

        return jsonify({
            'success': True,
            'customer': {
                'id':             customer['id'],
                'name':           customer['name'],
                'phone':          customer['phone'],
                'loyalty_points': customer['loyalty_points'],
                'visit_count':    customer['visit_count'],
                'total_spent':    float(customer['total_spent'])
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


# --- EXPORT SALES CSV ---
@app.route('/export_sales')
def export_sales():
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM sales ORDER BY sale_date DESC")
    sales_data = cursor.fetchall()
    cursor.close()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Order ID', 'Date & Time', 'Items Purchased',
                     'Total Amount (Rs)', 'Payment Method', 'Status'])

    for sale in sales_data:
        writer.writerow([
            f"#100{sale['id']}",
            sale['sale_date'],
            sale['items_summary'],
            sale['total_amount'],
            sale.get('payment_method', 'Cash'),
            sale['status']
        ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=LoungeCoffee_SalesReport.csv"}
    )


if __name__ == '__main__':
    app.run(debug=True)