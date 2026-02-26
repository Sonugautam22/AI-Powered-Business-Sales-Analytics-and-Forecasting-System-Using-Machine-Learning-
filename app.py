from flask import Flask, request, render_template, redirect, Response
import sqlite3
import matplotlib.pyplot as plt
import io
import base64

app = Flask(__name__)

# ----------------------------
# Create Table Automatically
# ----------------------------
def create_table():
    conn = sqlite3.connect('sales.db')
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT,
            quantity INTEGER,
            price REAL,
            sale_date TEXT
        )
    """)

    conn.commit()
    conn.close()

create_table()


# ----------------------------
# Home Route
# ----------------------------
@app.route('/')
def home():
    return render_template("index.html")


# ----------------------------
# Insert Data Route
# ----------------------------
@app.route('/add', methods=['POST'])
def add_data():
    product = request.form['product']
    quantity = request.form['quantity']
    price = request.form['price']
    date = request.form['date']

    conn = sqlite3.connect('sales.db')
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO sales (product_name, quantity, price, sale_date)
        VALUES (?, ?, ?, ?)
    """, (product, quantity, price, date))

    conn.commit()
    conn.close()

    return redirect('/view')


# ----------------------------
# Dashboard View Route
# ----------------------------
@app.route('/view')
def view_data():
    conn = sqlite3.connect('sales.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM sales")
    data = cursor.fetchall()

    cursor.execute("SELECT SUM(quantity * price) FROM sales")
    total_revenue = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(quantity) FROM sales")
    total_quantity = cursor.fetchone()[0]

    # Top Selling Product
    cursor.execute("""
        SELECT product_name, SUM(quantity) as total
        FROM sales
        GROUP BY product_name
        ORDER BY total DESC
        LIMIT 1
    """)
    top_product = cursor.fetchone()

    conn.close()

    if total_revenue is None:
        total_revenue = 0
    if total_quantity is None:
        total_quantity = 0
    if top_product is None:
        top_product = ("None", 0)

    return render_template(
        "view.html",
        data=data,
        total_revenue=total_revenue,
        total_quantity=total_quantity,
        top_product=top_product
    )


# ----------------------------
# Bar Chart Route
# ----------------------------
@app.route('/chart')
def chart():
    conn = sqlite3.connect('sales.db')
    cursor = conn.cursor()

    cursor.execute("""
        SELECT product_name, SUM(quantity)
        FROM sales
        GROUP BY product_name
    """)
    data = cursor.fetchall()
    conn.close()

    products = [row[0] for row in data]
    quantities = [row[1] for row in data]

    plt.figure()
    plt.bar(products, quantities)
    plt.xlabel("Product")
    plt.ylabel("Total Quantity Sold")
    plt.title("Product Wise Sales")

    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    graph_url = base64.b64encode(img.getvalue()).decode()
    plt.close()

    return render_template("chart.html", graph_url=graph_url)


# ----------------------------
# Pie Chart Route
# ----------------------------
@app.route('/pie')
def pie_chart():
    conn = sqlite3.connect('sales.db')
    cursor = conn.cursor()

    cursor.execute("""
        SELECT product_name, SUM(quantity * price)
        FROM sales
        GROUP BY product_name
    """)
    data = cursor.fetchall()
    conn.close()

    labels = [row[0] for row in data]
    revenues = [row[1] for row in data]

    plt.figure()
    plt.pie(revenues, labels=labels, autopct='%1.1f%%')
    plt.title("Revenue Distribution by Product")

    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    graph_url = base64.b64encode(img.getvalue()).decode()
    plt.close()

    return render_template("chart.html", graph_url=graph_url)


# ----------------------------
# CSV Download Route
# ----------------------------
@app.route('/download')
def download_csv():
    conn = sqlite3.connect('sales.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM sales")
    data = cursor.fetchall()
    conn.close()

    def generate():
        yield "id,product_name,quantity,price,sale_date\n"
        for row in data:
            yield f"{row[0]},{row[1]},{row[2]},{row[3]},{row[4]}\n"

    return Response(
        generate(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=sales.csv"}
    )


# ----------------------------
# Run App
# ----------------------------
if __name__ == '__main__':
    app.run(debug=True)