from flask import Flask, render_template, request
import sqlite3
import datetime
import os

app = Flask(__name__)
DATABASE = 'database.db'

# --- Database Setup ---
def init_db():
    with sqlite3.connect(DATABASE) as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            units INTEGER NOT NULL,
            month TEXT NOT NULL,
            amount REAL NOT NULL,
            paid_on TEXT NOT NULL
        )''')

# --- Bill Calculation ---
def calculate_bill(units):
    if units <= 100:
        return units * 1.5
    elif units <= 300:
        return 100 * 1.5 + (units - 100) * 3
    else:
        return 100 * 1.5 + 200 * 3 + (units - 300) * 5

# --- Routes ---
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/pay-bill', methods=['POST'])
def pay_bill():
    name = request.form['customerName']
    email = request.form['email']
    units = int(request.form['units'])
    month = request.form['billingMonth']
    amount = calculate_bill(units)
    paid_on = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO payments 
            (name, email, units, month, amount, paid_on)
            VALUES (?, ?, ?, ?, ?, ?)''',
            (name, email, units, month, amount, paid_on))
        conn.commit()

    return f"""
    <h2>✅ Payment Successful</h2>
    <p><strong>Name:</strong> {name}</p>
    <p><strong>Email:</strong> {email}</p>
    <p><strong>Units:</strong> {units} kWh</p>
    <p><strong>Billing Month:</strong> {month}</p>
    <p><strong>Total Amount:</strong> ₹{amount:.2f}</p>
    <a href='/'>Back to Home</a>
    """

# --- Start App ---
if __name__ == '__main__':
    if not os.path.exists(DATABASE):
        init_db()
    app.run(debug=True)
