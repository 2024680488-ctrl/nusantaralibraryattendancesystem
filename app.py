import random
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'super-secret-key'

# --- DATABASE SETUP ---
def init_db():
    conn = sqlite3.connect('nusantara.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS attendance 
                     (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                      name TEXT, role TEXT, collection TEXT, 
                      additional_info TEXT, timestamp TEXT)''')
    conn.commit()
    conn.close()

# --- AI LOGIC ---
def get_book_recommendation(collection):
    books = {
        "Special": ["Hikayat Hang Tuah", "Ancient Maps of Malay Archipelago", "Kitab Tib", "Sejarah Melayu: Royal Edition"],
        "General": ["Modern Python Programming", "The Art of Digital Libraries", "Introduction to Data Science", "Lighthouse"]
    }
    return random.choice(books.get(collection, books["General"]))

def get_admin_insight():
    insights = [
        "Peak hours: 2 PM - 4 PM. Ensure staff are ready.",
        "Special Collection interest is rising this week.",
        "System check: Database 'nusantara.db' is healthy.",
        "Tip: Remind guests to verify their email addresses."
    ]
    return random.choice(insights)

# --- ROUTES ---
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login', methods=['POST'])
def login():
    name = request.form['name']
    role = request.form['role']
    collection = request.form['collection']
    info = request.form.get('email') if role == 'Guest' else request.form.get('user_id')
    
    if role == 'Admin':
        if request.form.get('admin_id') == "admin123" and request.form.get('admin_pass') == "password123":
            session['user_name'] = name
            session['chosen_collection'] = collection
            save_to_db(name, role, collection, "ADMIN-AUTHORIZED")
            return redirect(url_for('admin_dashboard'))
        return "Wrong Admin ID or Password! <a href='/'>Try again</a>"
    
    session['user_name'], session['chosen_collection'] = name, collection
    save_to_db(name, role, collection, info)
    return render_template('user_view.html', name=name, role=role, rec=get_book_recommendation(collection), collection=collection)

def save_to_db(name, role, collection, info):
    time_now = datetime.now().strftime("%d-%m-%Y %I:%M %p")
    conn = sqlite3.connect('nusantara.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO attendance (name, role, collection, additional_info, timestamp) VALUES (?, ?, ?, ?, ?)",
                   (name, role, collection, info, time_now))
    conn.commit()
    conn.close()

@app.route('/dashboard')
def admin_dashboard():
    conn = sqlite3.connect('nusantara.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM attendance ORDER BY id DESC")
    all_data = cursor.fetchall()
    conn.close()
    return render_template('dashboard.html', name=session.get('user_name', 'Admin'), 
                           logs=all_data, total=len(all_data), rec=get_admin_insight())

@app.route('/edit/<int:id>')
def edit_page(id):
    conn = sqlite3.connect('nusantara.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM attendance WHERE id = ?", (id,))
    row = cursor.fetchone()
    conn.close()
    return render_template('edit.html', data=row)

@app.route('/update', methods=['POST'])
def update_data():
    conn = sqlite3.connect('nusantara.db')
    cursor = conn.cursor()
    cursor.execute("UPDATE attendance SET name=?, role=? WHERE id=?", 
                   (request.form['name'], request.form['role'], request.form['id']))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/delete/<int:id>')
def delete_attendance(id):
    conn = sqlite3.connect('nusantara.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM attendance WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=10000)