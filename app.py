from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "bookstore_secret"  # For session management

# DATABASE CONNECTION
def get_db_connection():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='',  # Change to your MySQL password
        database='bookstore'
    )

# HOME PAGE
@app.route('/')
def index():
    return render_template('signin.html')  # Default to Sign In page

# SIGN UP
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])  # Secure password

        conn = get_db_connection()
        cursor = conn.cursor()

        # Check if email exists
        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        existing_user = cursor.fetchone()

        if existing_user:
            flash("Email already exists! Please sign in.", "warning")
            return redirect(url_for('signup'))

        cursor.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                       (username, email, password))
        conn.commit()
        cursor.close()
        conn.close()

        flash("Account created successfully! Please Sign In.", "success")
        return redirect(url_for('signin'))

    return render_template('signup.html')

# SIGN IN 
@app.route('/signin', methods=['GET', 'POST'])
def signin():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash("Signed in successfully!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid email or password!", "danger")
            return redirect(url_for('signin'))

    return render_template('signin.html')

# DASHBOARD 
@app.route('/dashboard')
def dashboard():
    if 'user_id' in session:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM books")
        books = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('dashboard.html', books=books, username=session['username'])
    else:
        flash("Please Sign In first!", "warning")
        return redirect(url_for('signin'))

# ADD BOOK 
@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    if 'user_id' not in session:
        flash("Please Sign In first!", "warning")
        return redirect(url_for('signin'))

    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        price = request.form['price']
        quantity = request.form['quantity']

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO books (title, author, price, quantity) VALUES (%s, %s, %s, %s)",
                       (title, author, price, quantity))
        conn.commit()
        cursor.close()
        conn.close()

        flash("Book added successfully!", "success")
        return redirect(url_for('dashboard'))

    return render_template('add_book.html')

# LOGOUT
@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('signin'))

if __name__ == '__main__':
    app.run(debug=True)
