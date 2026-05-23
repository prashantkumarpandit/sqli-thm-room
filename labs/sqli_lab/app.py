import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Database path
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lab.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Drop table if exists to start fresh
    cursor.execute("DROP TABLE IF EXISTS products")
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            category TEXT,
            description TEXT,
            price TEXT,
            released INTEGER,
            icon TEXT
        )
    """)
    
    products = [
        # Released Products (released = 1)
        ("Golden Gift Box", "Gifts", "Premium hand-crafted box with gold leaf decorations and velvet lining.", "$49.99", 1, "🎁"),
        ("Scented Candle Set", "Gifts", "Luxurious hand-poured soy wax candles with lavender and vanilla essential oils.", "$24.99", 1, "🕯️"),
        ("Eco-Friendly Bamboo Bottle", "Lifestyle", "Insulated double-wall water bottle made of premium organic bamboo.", "$29.99", 1, "🍶"),
        ("Glass Wireless Charger", "Tech", "Sleek 15W fast-charging pad with ambient breathing LED indicator.", "$39.99", 1, "🔋"),
        ("Executive Rollerball Pen", "Corporate", "Elegant black lacquer pen with heavy chrome trims and smooth flow ink.", "$89.99", 1, "✒️"),
        ("Leather Portfolio Organizer", "Corporate", "Handmade genuine leather travel folder with tablet stand and pen loops.", "$79.99", 1, "💼"),
        
        # Unreleased / Hidden Products (released = 0)
        ("Super Secret Mystery Box [UNRELEASED]", "Gifts", "Highly classified prototype gift box containing secret alien technology. DO NOT RELEASE.", "$999.00", 0, "🛸"),
        ("Quantum Holographic Projector [UNRELEASED]", "Tech", "Experimental display system that projects real-time 3D holographic models in mid-air.", "$14,999.00", 0, "🔮"),
        ("Anti-Gravity Floating Boots [UNRELEASED]", "Lifestyle", "Revolutionary boots using magnetic levitation to hover 2 inches above the ground.", "$4,999.00", 0, "🥾")
    ]
    
    cursor.executemany("""
        INSERT INTO products (name, category, description, price, released, icon)
        VALUES (?, ?, ?, ?, ?, ?)
    """, products)
    
    conn.commit()
    conn.close()

# Initialize DB on startup
init_db()

@app.route('/')
def index():
    category = request.args.get('category', '')
    
    error = None
    query_executed = ""
    products_list = []
    solved = False
    
    if category:
        # Vulnerable SQL Query construction (concatenation)
        query_executed = f"SELECT * FROM products WHERE category = '{category}' AND released = 1"
        try:
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query_executed)
            rows = cursor.fetchall()
            products_list = [dict(row) for row in rows]
            conn.close()
            
            # Check if any unreleased product is returned in the list
            for p in products_list:
                if p['released'] == 0:
                    solved = True
                    break
        except sqlite3.Error as e:
            error = str(e)
    else:
        # Default view: show all released products
        query_executed = "SELECT * FROM products WHERE released = 1"
        try:
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query_executed)
            rows = cursor.fetchall()
            products_list = [dict(row) for row in rows]
            conn.close()
        except sqlite3.Error as e:
            error = str(e)

    # Categories list for filter buttons
    categories = ["Gifts", "Lifestyle", "Tech", "Corporate"]
    
    return render_template(
        'index.html',
        products=products_list,
        categories=categories,
        selected_category=category,
        query=query_executed,
        error=error,
        solved=solved
    )

@app.route('/reset')
def reset():
    init_db()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
