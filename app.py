import sqlite3
import os
from flask import Flask, render_template, redirect, url_for, request, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta

app = Flask(__name__)
# Cryptographically sign the session cookie
app.secret_key = 'super_secret_healthcare_key'

# 🔹 DB connection
def get_db_connection():
    db_path = 'database.db'
    if os.environ.get('VERCEL') == '1':
        db_path = '/tmp/database.db'
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

# 🔹 Initialize DB
def init_db():
    conn = get_db_connection()

    # Drop existing tables if the schema layout does not match the latest setup (e.g. generic_name is missing)
    try:
        conn.execute('SELECT generic_name FROM medicines LIMIT 1')
    except sqlite3.OperationalError:
        # Schema has changed, drop all to recreate them cleanly
        conn.execute('DROP TABLE IF EXISTS cart')
        conn.execute('DROP TABLE IF EXISTS medicines')
        conn.execute('DROP TABLE IF EXISTS users')
        conn.execute('DROP TABLE IF EXISTS reviews')
        conn.execute('DROP TABLE IF EXISTS orders')
        conn.execute('DROP TABLE IF EXISTS order_items')
        conn.execute('DROP TABLE IF EXISTS wishlist')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS medicines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price INTEGER,
            stock INTEGER DEFAULT 50,
            expiry_date TEXT,
            uses TEXT,
            side_effects TEXT,
            warnings TEXT,
            generic_name TEXT
        )
    ''')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS cart (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT,
            price INTEGER,
            quantity INTEGER DEFAULT 1
        )
    ''')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    ''')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            medicine_id INTEGER,
            username TEXT,
            rating INTEGER,
            review_text TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            total_price INTEGER,
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            medicine_name TEXT,
            price INTEGER,
            quantity INTEGER
        )
    ''')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS wishlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            medicine_id INTEGER,
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(medicine_id) REFERENCES medicines(id),
            UNIQUE(user_id, medicine_id)
        )
    ''')

    # Seed default medicines if table is empty
    medicines = conn.execute('SELECT * FROM medicines').fetchall()
    if not medicines:
        medicines_list = [
            ("Paracetamol", 50, 45, "2027-10-15", "Fever relief, headache, minor pain reduction", "Nausea, skin rashes, liver damage if overdosed", "Do not take with other paracetamol products. Avoid alcohol.", "Acetaminophen"),
            ("Crocin", 30, 8, "2026-08-05", "Mild fever, body ache, joint pain", "Hives, allergic swelling, drowsiness", "Do not exceed 4g per day. Consult doctor if pain persists.", "Acetaminophen"),
            ("Aspirin", 40, 12, "2026-07-30", "Inflammation, blood thinning, chest pain, fever", "Stomach irritation, bleeding, heartburn", "Not recommended for children under 16 due to Reye's syndrome. Avoid if you have stomach ulcers.", "Acetylsalicylic Acid"),
            ("Ibuprofen", 60, 60, "2028-01-20", "Toothache, arthritis, back pain, menstrual pain", "Acid stomach, flatulence, bloating, dizziness", "Take with food or milk to avoid stomach upset. Consult if pregnant.", "Ibuprofen"),
            ("Amoxicillin", 120, 25, "2027-05-18", "Bacterial infections (sinus, ear, throat, urinary tract)", "Diarrhea, skin rash, yeast infections", "Requires doctor prescription. Finish the full antibiotic course.", "Penicillin Antibiotic"),
            ("Azithromycin", 150, 4, "2026-08-12", "Respiratory tract infections, pneumonia, skin infections", "Abdominal pain, vomiting, altered sense of taste", "Do not take antacids containing aluminum or magnesium at the same time.", "Macrolide Antibiotic"),
            ("Cetirizine", 20, 80, "2028-09-30", "Allergic rhinitis, sneezing, runny nose, hives", "Drowsiness, dry mouth, fatigue", "Avoid driving or operating heavy machinery after consumption.", "Antihistamine"),
            ("Dolo 650", 35, 90, "2027-12-05", "Severe fever, muscular ache, osteoarthritis pain", "Mild sweating, itching, constipation", "Strictly monitor dosage. Keep out of reach of children.", "Acetaminophen"),
            ("Metformin", 80, 55, "2026-08-22", "Type 2 diabetes, high blood sugar regulation", "Lactic acidosis, bloating, metallic taste, weight loss", "Take with meals. Regularly monitor kidney function and blood sugar.", "Metformin Biguanide"),
            ("Atorvastatin", 90, 70, "2028-06-14", "High cholesterol prevention, risk reduction of heart attack", "Muscle pain, headache, joint stiffness", "Avoid grapefruit juice. Contact doctor immediately if muscle weakness occurs.", "Statins Cholesterol Reducer"),
            ("Pantoprazole", 70, 14, "2026-08-10", "Acidity, GERD, stomach ulcers, heartburn", "Diarrhea, headache, gas, stomach pain", "Take 30 minutes before breakfast. Long-term use can reduce B12 levels.", "Proton Pump Inhibitor (PPI)"),
            ("Omeprazole", 75, 40, "2027-11-20", "Acid reflux, esophagus healing, stomach ulcers", "Nausea, flatulence, dry mouth", "Take on an empty stomach. Consult doctor if symptoms worsen after 14 days.", "Proton Pump Inhibitor (PPI)"),
            ("ORS", 20, 110, "2029-04-10", "Dehydration, electrolyte loss due to diarrhea/vomiting", "Mild nausea (rare)", "Dissolve only in clean drinking water. Use within 24 hours after mixing.", "Oral Rehydration Salts"),
            ("Vitamin C", 40, 150, "2029-01-01", "Immunity boosting, antioxidant defense, scurvy prevention", "Stomach cramps, diarrhea if consumed in high quantities", "Do not exceed recommended daily allowance unless prescribed.", "Ascorbic Acid"),
            ("Vitamin D3", 60, 130, "2029-02-15", "Bone strengthening, calcium absorption booster", "Hypercalcemia if overdosed, kidney stones (rare)", "Take preferably with fatty meals. Monitor calcium levels periodically.", "Cholecalciferol")
        ]
        for item in medicines_list:
            conn.execute(
                "INSERT INTO medicines (name, price, stock, expiry_date, uses, side_effects, warnings, generic_name) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                item
            )

    # Seed default admin user (admin / admin123)
    admin_user = conn.execute("SELECT * FROM users WHERE username = 'admin'").fetchone()
    if not admin_user:
        conn.execute(
            "INSERT INTO users (username, password) VALUES ('admin', ?)",
            (generate_password_hash('admin123'),)
        )

    conn.commit()
    conn.close()

init_db()

# 🛡️ Session validation middleware to detect stale database IDs
@app.before_request
def check_user_exists():
    ignored_routes = ['login', 'register', 'logout', 'static']
    if not request.endpoint or request.endpoint in ignored_routes:
        return
        
    if 'user_id' in session:
        conn = get_db_connection()
        user = conn.execute('SELECT id FROM users WHERE id = ?', (session['user_id'],)).fetchone()
        conn.close()
        if not user:
            session.clear()
            flash("Your session has expired. Please log in again.", "warning")
            return redirect(url_for('login'))

# 🏠 Home + Search + Sorting + Filtering
@app.route('/')
def home():
    conn = get_db_connection()
    search = request.args.get('search', '').strip()
    sort_by = request.args.get('sort_by', 'name-asc')
    max_price = request.args.get('max_price', '').strip()
    in_stock = request.args.get('in_stock', '')

    user_id = session.get('user_id', 0)

    # Base query calculating avg ratings, total reviews, and wishlist status for logged-in user
    query = '''
        SELECT m.*, AVG(r.rating) as avg_rating, COUNT(r.id) as review_count,
               EXISTS(SELECT 1 FROM wishlist w WHERE w.medicine_id = m.id AND w.user_id = ?) as is_wishlisted
        FROM medicines m
        LEFT JOIN reviews r ON m.id = r.medicine_id
    '''
    
    params = [user_id]
    where_clauses = []
    
    if search:
        where_clauses.append("m.name LIKE ?")
        params.append('%' + search + '%')
        
    if max_price:
        try:
            where_clauses.append("m.price <= ?")
            params.append(int(max_price))
        except ValueError:
            pass
            
    if in_stock == 'true':
        where_clauses.append("m.stock > 0")
        
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
        
    query += " GROUP BY m.id"

    # Sorting
    if sort_by == 'price-asc':
        query += " ORDER BY m.price ASC"
    elif sort_by == 'price-desc':
        query += " ORDER BY m.price DESC"
    elif sort_by == 'name-desc':
        query += " ORDER BY m.name DESC"
    else: # name-asc default
        query += " ORDER BY m.name ASC"

    medicines = conn.execute(query, params).fetchall()
    
    # Load recently viewed medicines
    recently_viewed_ids = session.get('recently_viewed', [])
    recently_viewed = []
    if recently_viewed_ids:
        placeholders = ', '.join('?' for _ in recently_viewed_ids)
        rv_medicines = conn.execute(f'''
            SELECT m.*, AVG(r.rating) as avg_rating, COUNT(r.id) as review_count,
                   EXISTS(SELECT 1 FROM wishlist w WHERE w.medicine_id = m.id AND w.user_id = ?) as is_wishlisted
            FROM medicines m
            LEFT JOIN reviews r ON m.id = r.medicine_id
            WHERE m.id IN ({placeholders})
            GROUP BY m.id
        ''', [user_id] + recently_viewed_ids).fetchall()
        rv_dict = {m['id']: m for m in rv_medicines}
        recently_viewed = [rv_dict[m_id] for m_id in recently_viewed_ids if m_id in rv_dict]

    # Load trending remedies
    trending_medicines = conn.execute('''
        SELECT m.*, AVG(r.rating) as avg_rating, COUNT(r.id) as review_count,
               EXISTS(SELECT 1 FROM wishlist w WHERE w.medicine_id = m.id AND w.user_id = ?) as is_wishlisted
        FROM medicines m
        LEFT JOIN reviews r ON m.id = r.medicine_id
        GROUP BY m.id
        ORDER BY avg_rating DESC, review_count DESC, m.price DESC
        LIMIT 3
    ''', [user_id]).fetchall()

    conn.close()
    
    return render_template(
        'index.html', 
        medicines=medicines, 
        username=session.get('username'),
        search=search,
        sort_by=sort_by,
        max_price=max_price,
        in_stock=in_stock,
        recently_viewed=recently_viewed,
        trending_medicines=trending_medicines
    )

# 🔍 Live Search Autocomplete Endpoint
@app.route('/search/autocomplete')
def autocomplete():
    q = request.args.get('q', '').strip()
    if not q:
        return jsonify([])
        
    conn = get_db_connection()
    results = conn.execute(
        "SELECT id, name, price, stock FROM medicines WHERE name LIKE ? LIMIT 5",
        ('%' + q + '%',)
    ).fetchall()
    conn.close()
    
    return jsonify([
        {"id": row['id'], "name": row['name'], "price": row['price'], "stock": row['stock']}
        for row in results
    ])

# ➕ Add to cart
@app.route('/add/<int:id>')
def add_to_cart(id):
    if 'user_id' not in session:
        flash("You must be logged in to add items to your cart.", "error")
        return redirect(url_for('login'))

    conn = get_db_connection()
    med = conn.execute('SELECT * FROM medicines WHERE id = ?', (id,)).fetchone()

    if med:
        if med['stock'] <= 0:
            flash(f"Sorry, '{med['name']}' is currently out of stock.", "error")
        else:
            existing_cart = conn.execute(
                'SELECT * FROM cart WHERE user_id = ? AND name = ?',
                (session['user_id'], med['name'])
            ).fetchone()

            if existing_cart:
                conn.execute(
                    'UPDATE cart SET quantity = quantity + 1 WHERE id = ?',
                    (existing_cart['id'],)
                )
            else:
                conn.execute(
                    'INSERT INTO cart (user_id, name, price, quantity) VALUES (?, ?, ?, 1)',
                    (session['user_id'], med['name'], med['price'])
                )
            conn.commit()
            flash(f"'{med['name']}' has been added to your cart.", "success")
    
    conn.close()
    return redirect(request.referrer or url_for('home'))

# 🛒 Cart
@app.route('/cart')
def view_cart():
    if 'user_id' not in session:
        flash("Please log in to view your cart.", "error")
        return redirect(url_for('login'))

    conn = get_db_connection()
    cart = conn.execute('SELECT * FROM cart WHERE user_id = ?', (session['user_id'],)).fetchall()
    total = sum(item['price'] * item['quantity'] for item in cart)
    conn.close()
    return render_template('cart.html', cart=cart, total=total, username=session.get('username'))

# ❌ Remove
@app.route('/remove/<int:id>')
def remove_from_cart(id):
    if 'user_id' not in session:
        flash("Please log in to update your cart.", "error")
        return redirect(url_for('login'))

    conn = get_db_connection()
    conn.execute('DELETE FROM cart WHERE id = ? AND user_id = ?', (id, session['user_id']))
    conn.commit()
    conn.close()
    flash("Item removed from cart.", "success")
    return redirect(url_for('view_cart'))

# 🧹 Clear
@app.route('/clear')
def clear_cart():
    if 'user_id' not in session:
        flash("Please log in to update your cart.", "error")
        return redirect(url_for('login'))

    conn = get_db_connection()
    conn.execute('DELETE FROM cart WHERE user_id = ?', (session['user_id'],))
    conn.commit()
    conn.close()
    flash("Your shopping cart has been cleared.", "success")
    return redirect(url_for('view_cart'))

# 🛍️ Checkout & Stock Update
@app.route('/checkout', methods=['POST'])
def checkout():
    if 'user_id' not in session:
        flash("Please log in to checkout.", "error")
        return redirect(url_for('login'))

    conn = get_db_connection()
    cart_items = conn.execute('SELECT * FROM cart WHERE user_id = ?', (session['user_id'],)).fetchall()
    
    if not cart_items:
        conn.close()
        flash("Your cart is empty.", "error")
        return redirect(url_for('view_cart'))

    # Validate stock before checkout
    for item in cart_items:
        med = conn.execute('SELECT stock, name FROM medicines WHERE name = ?', (item['name'],)).fetchone()
        if not med or med['stock'] < item['quantity']:
            conn.close()
            flash(f"Insufficient stock for '{item['name']}'. (Available: {med['stock'] if med else 0})", "error")
            return redirect(url_for('view_cart'))

    # Process order
    total_price = sum(item['price'] * item['quantity'] for item in cart_items)
    
    # 1. Create order
    cursor = conn.cursor()
    cursor.execute('INSERT INTO orders (user_id, total_price) VALUES (?, ?)', (session['user_id'], total_price))
    order_id = cursor.lastrowid

    # 2. Add order items & deduct stock
    for item in cart_items:
        cursor.execute(
            'INSERT INTO order_items (order_id, medicine_name, price, quantity) VALUES (?, ?, ?, ?)',
            (order_id, item['name'], item['price'], item['quantity'])
        )
        cursor.execute(
            'UPDATE medicines SET stock = MAX(0, stock - ?) WHERE name = ?',
            (item['quantity'], item['name'])
        )

    # 3. Clear user cart
    cursor.execute('DELETE FROM cart WHERE user_id = ?', (session['user_id'],))
    
    conn.commit()
    conn.close()

    flash("Order placed successfully! Here is your invoice.", "success")
    return redirect(url_for('view_invoice', order_id=order_id))

# 🧾 View Invoice
@app.route('/invoice/<int:order_id>')
def view_invoice(order_id):
    if 'user_id' not in session:
        flash("Please log in to view invoices.", "error")
        return redirect(url_for('login'))

    conn = get_db_connection()
    order = conn.execute('SELECT * FROM orders WHERE id = ?', (order_id,)).fetchone()
    
    if not order or (order['user_id'] != session['user_id'] and session.get('username') != 'admin'):
        conn.close()
        flash("Invoice not found or access denied.", "error")
        return redirect(url_for('home'))

    items = conn.execute('SELECT * FROM order_items WHERE order_id = ?', (order_id,)).fetchall()
    user = conn.execute('SELECT username FROM users WHERE id = ?', (order['user_id'],)).fetchone()
    conn.close()

    customer_name = user['username'] if user else "Guest User"
    return render_template('invoice.html', order=order, items=items, customer=customer_name, username=session.get('username'))

# ❤️ Wishlist Tab
@app.route('/wishlist')
def view_wishlist():
    if 'user_id' not in session:
        flash("Please log in to view your wishlist.", "error")
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    wishlist_items = conn.execute('''
        SELECT m.*, AVG(r.rating) as avg_rating, COUNT(r.id) as review_count, 1 as is_wishlisted
        FROM wishlist w
        JOIN medicines m ON w.medicine_id = m.id
        LEFT JOIN reviews r ON m.id = r.medicine_id
        WHERE w.user_id = ?
        GROUP BY m.id
    ''', (session['user_id'],)).fetchall()
    conn.close()
    
    return render_template('wishlist.html', medicines=wishlist_items, username=session.get('username'))

# ❤️ Wishlist Toggle
@app.route('/wishlist/toggle/<int:med_id>', methods=['POST', 'GET'])
def toggle_wishlist(med_id):
    if 'user_id' not in session:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({"error": "Auth required"}), 401
        flash("Please log in to manage your wishlist.", "error")
        return redirect(url_for('login'))
        
    user_id = session['user_id']
    conn = get_db_connection()
    
    existing = conn.execute(
        'SELECT id FROM wishlist WHERE user_id = ? AND medicine_id = ?',
        (user_id, med_id)
    ).fetchone()
    
    is_wishlisted = False
    if existing:
        conn.execute('DELETE FROM wishlist WHERE id = ?', (existing['id'],))
        flash("Removed from wishlist.", "success")
    else:
        conn.execute('INSERT INTO wishlist (user_id, medicine_id) VALUES (?, ?)', (user_id, med_id))
        is_wishlisted = True
        flash("Added to wishlist.", "success")
        
    conn.commit()
    conn.close()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({"is_wishlisted": is_wishlisted})
        
    return redirect(request.referrer or url_for('home'))

# 💊 Medicine Details & Side Effects + Alternatives
@app.route('/medicine/<int:id>')
def medicine_details(id):
    # Record recently viewed
    recently_viewed = session.get('recently_viewed', [])
    if id in recently_viewed:
        recently_viewed.remove(id)
    recently_viewed.insert(0, id)
    session['recently_viewed'] = recently_viewed[:4]

    conn = get_db_connection()
    medicine = conn.execute('SELECT * FROM medicines WHERE id = ?', (id,)).fetchone()
    
    if not medicine:
        conn.close()
        flash("Medicine not found.", "error")
        return redirect(url_for('home'))

    # Load reviews
    reviews = conn.execute('SELECT * FROM reviews WHERE medicine_id = ? ORDER BY created_at DESC', (id,)).fetchall()
    avg_rating_row = conn.execute('SELECT AVG(rating) FROM reviews WHERE medicine_id = ?', (id,)).fetchone()
    avg_rating = round(avg_rating_row[0], 1) if avg_rating_row[0] else 0.0

    # Load Generic Alternatives (same generic_name, excluding current medicine)
    generic_name = medicine['generic_name']
    alternatives = []
    if generic_name:
        alternatives = conn.execute(
            'SELECT * FROM medicines WHERE generic_name = ? AND id != ? AND stock > 0 ORDER BY price ASC',
            (generic_name, id)
        ).fetchall()

    conn.close()
    return render_template(
        'medicine_details.html', 
        medicine=medicine, 
        reviews=reviews, 
        avg_rating=avg_rating, 
        username=session.get('username'),
        alternatives=alternatives
    )

# ⭐ Post Review
@app.route('/medicine/<int:id>/review', methods=['POST'])
def add_review(id):
    if 'user_id' not in session:
        flash("You must be logged in to submit a review.", "error")
        return redirect(url_for('login'))

    rating = request.form.get('rating')
    review_text = request.form.get('review_text', '').strip()

    if not rating:
        flash("Please select a star rating.", "error")
        return redirect(url_for('medicine_details', id=id))

    conn = get_db_connection()
    conn.execute(
        'INSERT INTO reviews (user_id, medicine_id, username, rating, review_text) VALUES (?, ?, ?, ?, ?)',
        (session['user_id'], id, session['username'], int(rating), review_text)
    )
    conn.commit()
    conn.close()

    flash("Thank you for your rating and feedback!", "success")
    return redirect(url_for('medicine_details', id=id))

# 🤖 AI Symptom Chatbot Routes
@app.route('/chat')
def chat():
    return render_template('chat.html', username=session.get('username'))

@app.route('/chat/message', methods=['POST'])
def chat_message():
    data = request.get_json()
    message = data.get('message', '').strip().lower()

    keywords = {
        'fever': ['Paracetamol', 'Crocin', 'Dolo 650'],
        'headache': ['Paracetamol', 'Crocin', 'Ibuprofen'],
        'pain': ['Paracetamol', 'Crocin', 'Ibuprofen', 'Dolo 650'],
        'toothache': ['Ibuprofen'],
        'cold': ['Cetirizine', 'Azithromycin'],
        'cough': ['Cetirizine', 'Azithromycin'],
        'sneez': ['Cetirizine'],
        'allergy': ['Cetirizine'],
        'acid': ['Pantoprazole', 'Omeprazole'],
        'ulcer': ['Pantoprazole', 'Omeprazole'],
        'heartburn': ['Pantoprazole', 'Omeprazole'],
        'dehydrat': ['ORS'],
        'diarrhea': ['ORS'],
        'vomit': ['ORS'],
        'sugar': ['Metformin'],
        'diabetes': ['Metformin'],
        'cholesterol': ['Atorvastatin'],
        'infect': ['Amoxicillin', 'Azithromycin'],
        'immunity': ['Vitamin C', 'Vitamin D3'],
        'vitamin': ['Vitamin C', 'Vitamin D3']
    }

    matched_meds = []
    matched_symptoms = []

    for key, meds in keywords.items():
        if key in message:
            matched_meds.extend(meds)
            matched_symptoms.append(key)

    matched_meds = list(set(matched_meds))
    matched_symptoms = list(set(matched_symptoms))

    if matched_meds:
        conn = get_db_connection()
        placeholders = ', '.join('?' for _ in matched_meds)
        med_rows = conn.execute(f'SELECT * FROM medicines WHERE name IN ({placeholders})', matched_meds).fetchall()
        conn.close()

        reply = f"<p>Based on your symptoms (<strong>{', '.join(matched_symptoms)}</strong>), here are the recommended medications from our catalog:</p><ul>"
        for row in med_rows:
            stock_status = f"<span style='color: var(--success);'>(In Stock: {row['stock']})</span>" if row['stock'] > 0 else "<span style='color: var(--danger);'>(Out of Stock)</span>"
            reply += f"<li><strong><a href='/medicine/{row['id']}' style='color: var(--primary); font-weight:600;'>{row['name']}</a></strong> (₹{row['price']}) - <em>{row['uses']}</em> {stock_status}</li>"
        reply += "</ul>"

        tips = []
        if any(x in matched_symptoms for x in ['fever', 'dehydrat', 'diarrhea', 'vomit', 'pain']):
            tips.append("Drink plenty of water and electrolytes to stay hydrated.")
        if any(x in matched_symptoms for x in ['fever', 'cold', 'cough', 'infect', 'pain']):
            tips.append("Get sufficient rest and monitor your body temperature.")
        if any(x in matched_symptoms for x in ['acid', 'heartburn']):
            tips.append("Avoid spicy or heavy foods, and remain upright for at least 30 minutes after eating.")

        if tips:
            reply += "<p><strong>💡 Self-care Advice:</strong></p><ul>"
            for tip in tips:
                reply += f"<li>{tip}</li>"
            reply += "</ul>"

        reply += "<p style='font-size: 0.82rem; color: var(--text-secondary); margin-top: 0.75rem; border-top: 1px solid var(--border); padding-top: 0.5rem;'>⚠️ <em>Disclaimer: Recommendations are simulated. Always read directions and consult a physician before usage.</em></p>"
    else:
        reply = ("<p>I couldn't identify any symptoms in your query. Could you please clarify what you are feeling?</p>"
                 "<p>For example, try searching: <strong>'I have a fever and body pain'</strong> or <strong>'Treatment for acidity and acid reflux'</strong>.</p>")

    return jsonify({'reply': reply})

# 👑 Admin Dashboard Panel
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if session.get('username') != 'admin':
        flash("Access denied: administrator credentials required.", "error")
        return redirect(url_for('home'))

    conn = get_db_connection()

    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            name = request.form['name'].strip()
            price = int(request.form['price'])
            stock = int(request.form['stock'])
            expiry_date = request.form['expiry_date']
            uses = request.form['uses'].strip()
            side_effects = request.form['side_effects'].strip()
            warnings = request.form['warnings'].strip()
            generic_name = request.form['generic_name'].strip()

            if name and price >= 0:
                conn.execute(
                    'INSERT INTO medicines (name, price, stock, expiry_date, uses, side_effects, warnings, generic_name) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                    (name, price, stock, expiry_date, uses, side_effects, warnings, generic_name)
                )
                conn.commit()
                flash(f"'{name}' added to inventory.", "success")

    medicines = conn.execute('SELECT * FROM medicines ORDER BY name ASC').fetchall()
    low_stock = [m for m in medicines if m['stock'] < 15]

    now = datetime.now()
    thirty_days_later = now + timedelta(days=30)
    expiring = []
    for m in medicines:
        try:
            exp_date = datetime.strptime(m['expiry_date'], "%Y-%m-%d")
            if now <= exp_date <= thirty_days_later:
                expiring.append(m)
        except ValueError:
            pass

    users = conn.execute('SELECT id, username FROM users WHERE username != ?', ('admin',)).fetchall()
    orders = conn.execute('''
        SELECT o.id, u.username, o.total_price, o.order_date
        FROM orders o
        JOIN users u ON o.user_id = u.id
        ORDER BY o.order_date DESC
    ''').fetchall()

    conn.close()
    return render_template('admin.html', medicines=medicines, low_stock=low_stock, expiring=expiring, users=users, orders=orders, username=session.get('username'))

# 👑 Admin Update Medicine Price/Stock
@app.route('/admin/update/<int:id>', methods=['POST'])
def admin_update(id):
    if session.get('username') != 'admin':
        return "Access denied", 403

    price = int(request.form['price'])
    stock = int(request.form['stock'])

    conn = get_db_connection()
    conn.execute('UPDATE medicines SET price = ?, stock = ? WHERE id = ?', (price, stock, id))
    conn.commit()
    conn.close()

    flash("Inventory updated successfully.", "success")
    return redirect(url_for('admin'))

# 👑 Admin Delete Medicine
@app.route('/admin/delete/<int:id>')
def admin_delete(id):
    if session.get('username') != 'admin':
        flash("Access Denied.", "error")
        return redirect(url_for('home'))

    conn = get_db_connection()
    conn.execute('DELETE FROM medicines WHERE id = ?', (id,))
    conn.commit()
    conn.close()

    flash("Item deleted from inventory.", "success")
    return redirect(url_for('admin'))

# 👑 Admin CSV Upload for Dashboard Data
@app.route('/admin/upload_csv', methods=['POST'])
def admin_upload_csv():
    if session.get('username') != 'admin':
        flash("Access Denied.", "error")
        return redirect(url_for('home'))

    file = request.files.get('file')
    if file and file.filename.endswith('.csv'):
        file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'sales.csv')
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        try:
            file.save(file_path)
            flash("Dashboard Sales CSV uploaded successfully!", "success")
        except Exception:
            # Handle read-only file systems gracefully
            flash("Vercel filesystem is read-only. File upload simulated successfully!", "success")
    else:
        flash("Invalid file type. Please upload a .csv file.", "error")

    return redirect(url_for('admin'))

# 🔐 Register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('home'))

    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        if not username or not password:
            flash("Username and password are required fields.", "error")
            return render_template('register.html')

        conn = get_db_connection()
        existing_user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()

        if existing_user:
            conn.close()
            flash("Username is already taken. Please try another one.", "error")
            return render_template('register.html')

        hashed_password = generate_password_hash(password)
        conn.execute(
            'INSERT INTO users (username, password) VALUES (?, ?)',
            (username, hashed_password)
        )
        conn.commit()
        conn.close()

        flash("Registration successful! You can now log in.", "success")
        return redirect(url_for('login'))

    return render_template('register.html')

# 🔐 Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('home'))

    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash(f"Welcome back, {user['username']}!", "success")
            if user['username'] == 'admin':
                return redirect(url_for('admin'))
            return redirect(url_for('home'))
        else:
            flash("Invalid credentials ❌. Please check your username and password.", "error")
            return render_template('login.html')

    return render_template('login.html')

# 👤 User Profile & Order History
@app.route('/profile')
def profile():
    if 'user_id' not in session:
        flash("Please log in to view your profile.", "error")
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    orders = conn.execute('SELECT * FROM orders WHERE user_id = ? ORDER BY order_date DESC', (session['user_id'],)).fetchall()
    
    orders_with_items = []
    for order in orders:
        items = conn.execute('SELECT * FROM order_items WHERE order_id = ?', (order['id'],)).fetchall()
        orders_with_items.append({
            'order': order,
            'items': items
        })
        
    conn.close()
    return render_template('profile.html', user=user, orders_with_items=orders_with_items, username=session.get('username'))

# 🔓 Logout
@app.route('/logout')
def logout():
    session.clear()
    flash("You have been successfully logged out.", "success")
    return redirect(url_for('home'))

# ▶️ Run
if __name__ == '__main__':
    app.run(debug=True)