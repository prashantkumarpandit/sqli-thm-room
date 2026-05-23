import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Database path
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'oracle_lab.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Drop tables to start fresh
    cursor.execute("DROP TABLE IF EXISTS products")
    cursor.execute("DROP TABLE IF EXISTS dual")
    cursor.execute('DROP TABLE IF EXISTS "v$version"')
    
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
    
    # Create Oracle DUAL table simulation (DUAL contains 1 column 'dummy' and 1 row 'X')
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dual (
            dummy TEXT
        )
    """)
    cursor.execute("INSERT INTO dual (dummy) VALUES ('X')")
    
    # Create Oracle v$version simulation table (mapped with double quotes to support special char $)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS "v$version" (
            banner TEXT,
            con_id INTEGER
        )
    """)
    
    # Insert realistic Oracle Version Strings
    version_rows = [
        ("Oracle Database 19c Enterprise Edition Release 19.0.0.0.0 - Production", 0),
        ("Version 19.3.0.0.0", 0)
    ]
    cursor.executemany('INSERT INTO "v$version" (banner, con_id) VALUES (?, ?)', version_rows)
    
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
        # Selects exactly 2 columns to mimic standard Union attacks requiring matching column numbers
        query_executed = f"SELECT name, description FROM products WHERE category = '{category}' AND released = 1"
        
        # Realistic Oracle Error Simulation:
        # If the user tries a UNION without selecting from DUAL on SQLite, SQLite might pass it, 
        # but in Oracle, FROM is mandatory. Let's throw standard Oracle syntax errors for education:
        if "UNION" in query_executed.upper():
            union_part = query_executed.upper().split("UNION")[-1]
            if "FROM" not in union_part:
                error = "ORA-00923: FROM keyword not found where expected"
            elif "DUAL" not in union_part and "V$VERSION" not in union_part:
                # SQLite allows SELECT without FROM, but Oracle throws error:
                error = "ORA-00923: FROM keyword not found where expected (Oracle requires FROM clause for all SELECT queries)"
        
        if not error:
            try:
                conn = sqlite3.connect(DB_PATH)
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                # Execute vulnerable SQL direct query
                cursor.execute(query_executed)
                rows = cursor.fetchall()
                products_list = [dict(row) for row in rows]
                conn.close()
                
                # Check if Oracle Version string was retrieved and loaded on screen
                for row in products_list:
                    # If the 'name' column or 'description' column contains the Oracle banner, lab is solved!
                    if row['name'] and "Oracle Database 19c" in row['name']:
                        solved = True
                        break
                    if row['description'] and "Oracle Database 19c" in row['description']:
                        solved = True
                        break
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
    app.run(host='0.0.0.0', port=5003, debug=True)
