from flask import Flask, render_template, request, redirect, url_for  
import sqlite3
from datetime import datetime

app = Flask(__name__) 

def init_db(): 
    conn = sqlite3.connect('expenses.db') 
    cursor = conn.cursor() 
    cursor.execute('''      
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            category TEXT,
            amount REAL,
            description TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS budget (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT UNIQUE,
            amount REAL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            first_name TEXT,
            last_name TEXT
        )
    ''') 
    conn.commit() 
    conn.close() 

@app.route('/') 
def index(): 
    conn = sqlite3.connect('expenses.db') 
    cursor = conn.cursor()
    cursor.execute('SELECT first_name, last_name FROM users WHERE id = 1') 
    user = cursor.fetchone() 

    full_name = f"{user[0]} {user[1]}" if user else "User Name" 
    
    cursor.execute('SELECT * FROM expenses ORDER BY date') 
    expenses = cursor.fetchall()
    monthly_totals = {}
    category_totals = {}
    current_month = datetime.now().strftime('%Y-%m')
    current_month_expenses = 0

    
    for expense in expenses:
        date = expense[1]
        month = date[:7] 
        amount = expense[3]
        category = expense[2]
        
        if month in monthly_totals:
            monthly_totals[month] += amount
        else:
            monthly_totals[month] = amount
        
        if category in category_totals:
            category_totals[category] += amount
        else:
            category_totals[category] = amount

        if month == current_month:
            current_month_expenses += amount
    
    cursor.execute('SELECT amount FROM budget WHERE month = ?', (current_month,))
    budget = cursor.fetchone()
    current_budget = budget[0] if budget else 0 
    remaining_budget = current_budget - current_month_expenses 

    conn.close() 

    monthly_labels = sorted(monthly_totals.keys()) 
    monthly_data = [monthly_totals[month] for month in monthly_labels] 
    category_labels = list(category_totals.keys()) 
    category_data = list(category_totals.values()) 
    
    return render_template(
        'index.html',
        full_name=full_name,
        expenses=expenses,
        monthly_labels=monthly_labels,
        monthly_data=monthly_data,
        category_labels=category_labels,
        category_data=category_data,
        current_budget=current_budget,
        remaining_budget=remaining_budget
    )

@app.route('/set_budget', methods=['GET', 'POST']) 
def set_budget():
    current_month = datetime.now().strftime('%Y-%m')
    if request.method == 'POST':
        amount = float(request.form['budget'])
        conn = sqlite3.connect('expenses.db')
        cursor = conn.cursor()
        cursor.execute('INSERT OR REPLACE INTO budget (month, amount) VALUES (?, ?)', (current_month, amount))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    return render_template('set_budget.html')

@app.route('/profile', methods=['GET', 'POST']) 
def profile():
    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()
    
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']

        cursor.execute('SELECT * FROM users WHERE id = 1')
        user = cursor.fetchone()

        if user:
            cursor.execute('UPDATE users SET first_name = ?, last_name = ? WHERE id = 1', (first_name, last_name))
        else:
            cursor.execute('INSERT INTO users (id, first_name, last_name) VALUES (1, ?, ?)', (first_name, last_name))

        conn.commit()
        conn.close()
        return redirect(url_for('profile')) 
    
    cursor.execute('SELECT first_name, last_name FROM users WHERE id = 1')
    user = cursor.fetchone()
    conn.close()

    full_name = f"{user[0]} {user[1]}" if user else "User Name"
    return render_template('profile.html', full_name=full_name, user=user) 

@app.route('/add', methods=['GET', 'POST'])
def add_expense():
    
    if request.method == 'POST':
        date = request.form['date']
        category = request.form['category']
        amount = float(request.form['amount'])
        description = request.form['description']
        
        conn = sqlite3.connect('expenses.db')
        cursor = conn.cursor()
        cursor.execute('INSERT INTO expenses (date, category, amount, description) VALUES (?, ?, ?, ?)',
                       (date, category, amount, description))
        conn.commit()
        conn.close()

        return redirect(url_for('index')) 
    return render_template('add_expense.html')

@app.route('/manage_expenses')
def manage_expenses():
    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM expenses')
    expenses = cursor.fetchall()
    conn.close()
    return render_template('manage_expenses.html', expenses=expenses)

@app.route('/delete/<int:expense_id>', methods=['POST'])
def delete_expense(expense_id):
    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM expenses WHERE id = ?', (expense_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index')) 

@app.route('/contact')
def contact():
    return render_template('contact.html')

if __name__ == '__main__': 
    init_db() 
    app.run(debug=True) 