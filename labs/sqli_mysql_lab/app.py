import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Database path
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mysql_lab.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Drop tables to start fresh
    cursor.execute("DROP TABLE IF EXISTS products")
    
    # Create products table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            description TEXT,
            category TEXT,
            price TEXT,
            released INTEGER,
            icon TEXT
        )
    """)
    
    # Insert Dummy Products
    products = [
        ("Classic Premium Gifts", "Collectibles that spark premium vintage joy.", "Gifts", "$59.99", 1, "🎁"),
        ("Neon Ambient Smartlight", "Breathtaking multi-gradient smart desk light.", "Tech", "$45.00", 1, "💡"),
        ("Minimalist Leather Wallet", "Hand-stitched full-grain secure leather pockets.", "Lifestyle", "$29.99", 1, "💳"),
        ("Signature Fountain Pen", "Weighted metallic ink dispenser with iridium nib.", "Corporate", "$110.00", 1, "✒️")
    ]
    
    cursor.executemany("""
        INSERT INTO products (name, description, category, price, released, icon)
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
    
    # Categories list for dropdown menu
    categories = ["Gifts", "Lifestyle", "Tech", "Corporate"]
    
    if category:
        # ⚠️ VULNERABILITY POINT: String Concatenation!
        query_executed = f"SELECT name, description FROM products WHERE category = '{category}' AND released = 1"
        
        # MySQL & Microsoft SQL Server Mock Checks:
        # Check if the comment character has a trailing space (MySQL requirement for double-dashes)
        # If user writes '--' without a space, throw SQL syntax error:
        if "--" in category and not category.endswith("-- ") and not "-- " in category and not "#" in category:
            error = "You have an error in your SQL syntax; check the manual that corresponds to your MySQL server version for the right syntax to use near '--' at line 1 (MySQL requires a trailing space or control character after '--')"
        
        if not error:
            # If the user successfully queried @@version or version() via UNION injection:
            if "UNION" in query_executed.upper() and ("@@VERSION" in query_executed.upper() or "VERSION()" in query_executed.upper()):
                # Check for correct columns matching count (exactly 2)
                # Split the union part
                union_part = query_executed.upper().split("UNION")[-1]
                # Check how many SELECT columns are present
                cols_count = union_part.split("SELECT")[-1].split("#")[0].split("--")[0].strip().split(",")
                
                if len(cols_count) != 2:
                    error = "The used SELECT statements have a different number of columns (MySQL Error 1222)"
                else:
                    # Successfully extracted! We load the simulated version row
                    products_list = [
                        {"name": "8.0.32-0ubuntu0.22.04.2 (Ubuntu)", "description": "Microsoft SQL Server 2022 (RTM) - 16.0.1000.6 (X64) System View Release"},
                        {"name": "Classic Premium Gifts", "description": "Collectibles that spark premium vintage joy."}
                    ]
                    solved = True
            else:
                # Standard SQLite connection and search
                try:
                    conn = sqlite3.connect(DB_PATH)
                    conn.row_factory = sqlite3.Row
                    cursor = conn.cursor()
                    
                    # Execute query
                    # Replace MySQL standard comments # with -- for SQLite parser safety
                    sqlite_query = query_executed.replace("#", "--")
                    cursor.execute(sqlite_query)
                    rows = cursor.fetchall()
                    products_list = [dict(row) for row in rows]
                    conn.close()
                except sqlite3.Error as e:
                    error = str(e)
    else:
        # Default query returning safe products
        query_executed = "SELECT name, description FROM products WHERE released = 1"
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
    app.run(host='0.0.0.0', port=5004, debug=True)
