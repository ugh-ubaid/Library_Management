from flask import Flask, render_template, request, redirect, url_for
import mysql.connector
from datetime import date

app = Flask(__name__)

# -------------------------------
# Database Connection
# -------------------------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="password",  # Replace with your MySQL password
    database="library_db"
)
cursor = db.cursor(dictionary=True)

# -------------------------------
# Dashboard
# -------------------------------
@app.route('/')
def index():
    cursor.execute("SELECT COUNT(*) AS total_books FROM books")
    total_books = cursor.fetchone()['total_books']
    cursor.execute("SELECT COUNT(*) AS total_borrowers FROM borrowers")
    total_borrowers = cursor.fetchone()['total_borrowers']
    cursor.execute("SELECT COUNT(*) AS issued_books FROM transactions WHERE status='Issued'")
    issued_books = cursor.fetchone()['issued_books']
    return render_template("index.html", total_books=total_books,
                           total_borrowers=total_borrowers, issued_books=issued_books)

# -------------------------------
# Books Routes
# -------------------------------
@app.route('/books')
def books():
    cursor.execute("SELECT * FROM books")
    all_books = cursor.fetchall()
    return render_template('books.html', books=all_books)

@app.route('/add_book', methods=['POST'])
def add_book():
    title = request.form['title']
    author = request.form['author']
    isbn = request.form['isbn']
    quantity = request.form['quantity']
    cursor.execute("INSERT INTO books (title, author, isbn, quantity) VALUES (%s,%s,%s,%s)",
                   (title, author, isbn, quantity))
    db.commit()
    return redirect(url_for('books'))

@app.route('/edit_book/<int:id>', methods=['GET','POST'])
def edit_book(id):
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        isbn = request.form['isbn']
        quantity = request.form['quantity']
        cursor.execute("UPDATE books SET title=%s, author=%s, isbn=%s, quantity=%s WHERE book_id=%s",
                       (title, author, isbn, quantity, id))
        db.commit()
        return redirect(url_for('books'))
    else:
        cursor.execute("SELECT * FROM books WHERE book_id=%s", (id,))
        book = cursor.fetchone()
        return render_template('edit_book.html', book=book)

@app.route('/delete_book/<int:id>')
def delete_book(id):
    cursor.execute("DELETE FROM books WHERE book_id=%s", (id,))
    db.commit()
    return redirect(url_for('books'))

# -------------------------------
# Borrowers Routes
# -------------------------------
@app.route('/borrowers')
def borrowers():
    cursor.execute("SELECT * FROM borrowers")
    all_borrowers = cursor.fetchall()
    return render_template('borrowers.html', borrowers=all_borrowers)

@app.route('/add_borrower', methods=['POST'])
def add_borrower():
    name = request.form['name']
    email = request.form['email']
    contact = request.form['contact']
    cursor.execute("INSERT INTO borrowers (name,email,contact) VALUES (%s,%s,%s)", (name,email,contact))
    db.commit()
    return redirect('/borrowers')

@app.route('/edit_borrower/<int:id>', methods=['GET','POST'])
def edit_borrower(id):
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        contact = request.form['contact']
        cursor.execute("UPDATE borrowers SET name=%s, email=%s, contact=%s WHERE borrower_id=%s",
                       (name,email,contact,id))
        db.commit()
        return redirect('/borrowers')
    else:
        cursor.execute("SELECT * FROM borrowers WHERE borrower_id=%s", (id,))
        borrower = cursor.fetchone()
        return render_template('edit_borrower.html', borrower=borrower)

@app.route('/delete_borrower/<int:id>')
def delete_borrower(id):
    cursor.execute("DELETE FROM borrowers WHERE borrower_id=%s", (id,))
    db.commit()
    return redirect('/borrowers')

# -------------------------------
# Transactions Routes
# -------------------------------
@app.route('/transactions')
def transactions():
    cursor.execute("""
    SELECT t.transaction_id, b.title AS book_title, br.name AS borrower_name,
           t.issue_date, t.return_date, t.status
    FROM transactions t
    JOIN books b ON t.book_id = b.book_id
    JOIN borrowers br ON t.borrower_id = br.borrower_id
    """)
    txns = cursor.fetchall()
    cursor.execute("SELECT * FROM books WHERE quantity > 0")
    books = cursor.fetchall()
    cursor.execute("SELECT * FROM borrowers")
    borrowers = cursor.fetchall()
    return render_template('transactions.html', transactions=txns, books=books, borrowers=borrowers)

@app.route('/issue_book', methods=['POST'])
def issue_book():
    book_id = request.form['book_id']
    borrower_id = request.form['borrower_id']
    today = date.today()
    cursor.execute("INSERT INTO transactions (book_id, borrower_id, issue_date) VALUES (%s,%s,%s)",
                   (book_id, borrower_id, today))
    cursor.execute("UPDATE books SET quantity=quantity-1 WHERE book_id=%s", (book_id,))
    db.commit()
    return redirect('/transactions')

@app.route('/return_book/<int:id>')
def return_book(id):
    today = date.today()
    # Update transaction status
    cursor.execute("UPDATE transactions SET status='Returned', return_date=%s WHERE transaction_id=%s", (today,id))
    # Increase book quantity
    cursor.execute("UPDATE books SET quantity=quantity+1 WHERE book_id=(SELECT book_id FROM transactions WHERE transaction_id=%s)", (id,))
    db.commit()
    return redirect('/transactions')

# -------------------------------
# Run App
# -------------------------------
if __name__ == "__main__":
    app.run(debug=True)
