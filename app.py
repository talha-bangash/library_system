# app.py - Flask Backend
# Covers: Books (Module 2 DOCX), Members (Module 2 PDF), Issue Book (Module 3)

from flask import Flask, request, jsonify, render_template
from db import get_db

app = Flask(__name__)


# ══════════════════════════════════════════════
#  PAGE ROUTES  (render HTML pages)
# ══════════════════════════════════════════════

@app.route('/')
def home():
    return render_template('view_books.html')

@app.route('/books/add')
def add_book_page():
    return render_template('add_book.html')

@app.route('/books/view')
def view_books_page():
    return render_template('view_books.html')

@app.route('/members/add')
def add_member_page():
    return render_template('add_member.html')

@app.route('/members/view')
def view_members_page():
    return render_template('view_members.html')

@app.route('/members/edit/<int:id>')
def edit_member_page(id):
    return render_template('edit_member.html', member_id=id)

@app.route('/issue')
def issue_book_page():
    return render_template('issue_book.html')


# ══════════════════════════════════════════════
#  BOOKS API
# ══════════════════════════════════════════════

@app.route('/api/books', methods=['POST'])
def add_book():
    data = request.get_json()
    title    = data.get('title', '').strip()
    author   = data.get('author', '').strip()
    category = data.get('category', '').strip()
    isbn     = data.get('isbn', '').strip()
    quantity = data.get('quantity', 1)

    if not title or not author:
        return jsonify({'error': 'Title and Author are required'}), 400

    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO books (title, author, category, isbn, quantity) VALUES (%s,%s,%s,%s,%s)",
            (title, author, category, isbn or None, quantity)
        )
        conn.commit()
        return jsonify({'message': 'Book added successfully!', 'id': cursor.lastrowid}), 201
    except Exception as e:
        if '1062' in str(e):
            return jsonify({'error': 'ISBN already exists'}), 409
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close(); conn.close()


@app.route('/api/books', methods=['GET'])
def get_books():
    search = request.args.get('search', '').strip()
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    if search:
        like = f"%{search}%"
        cursor.execute(
            "SELECT * FROM books WHERE title LIKE %s OR author LIKE %s OR category LIKE %s OR isbn LIKE %s",
            (like, like, like, like)
        )
    else:
        cursor.execute("SELECT * FROM books ORDER BY id DESC")
    books = cursor.fetchall()
    cursor.close(); conn.close()
    return jsonify(books)


@app.route('/api/books/<int:id>', methods=['DELETE'])
def delete_book(id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM books WHERE id = %s", (id,))
    conn.commit()
    cursor.close(); conn.close()
    return jsonify({'message': 'Book deleted'})


# ══════════════════════════════════════════════
#  MEMBERS API
# ══════════════════════════════════════════════

@app.route('/api/members', methods=['POST'])
def add_member():
    data = request.get_json()
    name    = data.get('name', '').strip()
    email   = data.get('email', '').strip()
    phone   = data.get('phone', '').strip()
    address = data.get('address', '').strip()

    if not name or not email:
        return jsonify({'error': 'Name and Email are required'}), 400

    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO members (name, email, phone, address) VALUES (%s,%s,%s,%s)",
            (name, email, phone, address)
        )
        conn.commit()
        return jsonify({'message': 'Member added!', 'id': cursor.lastrowid}), 201
    except Exception as e:
        if '1062' in str(e):
            return jsonify({'error': 'Email already registered'}), 409
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close(); conn.close()


@app.route('/api/members', methods=['GET'])
def get_members():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM members ORDER BY id DESC")
    members = cursor.fetchall()
    cursor.close(); conn.close()
    return jsonify(members)


@app.route('/api/members/<int:id>', methods=['GET'])
def get_member(id):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM members WHERE id = %s", (id,))
    member = cursor.fetchone()
    cursor.close(); conn.close()
    if not member:
        return jsonify({'error': 'Member not found'}), 404
    return jsonify(member)


@app.route('/api/members/<int:id>', methods=['PUT'])
def update_member(id):
    data = request.get_json()
    name    = data.get('name', '').strip()
    email   = data.get('email', '').strip()
    phone   = data.get('phone', '').strip()
    address = data.get('address', '').strip()

    if not name or not email:
        return jsonify({'error': 'Name and Email are required'}), 400

    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE members SET name=%s, email=%s, phone=%s, address=%s WHERE id=%s",
            (name, email, phone, address, id)
        )
        conn.commit()
        return jsonify({'message': 'Member updated!'})
    except Exception as e:
        if '1062' in str(e):
            return jsonify({'error': 'Email already in use'}), 409
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close(); conn.close()


@app.route('/api/members/<int:id>', methods=['DELETE'])
def delete_member(id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM members WHERE id = %s", (id,))
    conn.commit()
    cursor.close(); conn.close()
    return jsonify({'message': 'Member deleted'})


# ══════════════════════════════════════════════
#  ISSUE BOOK API
# ══════════════════════════════════════════════

@app.route('/api/issue', methods=['POST'])
def issue_book():
    data      = request.get_json()
    member_id  = data.get('member_id')
    book_id    = data.get('book_id')
    issue_date = data.get('issue_date')
    due_date   = data.get('due_date')

    if not all([member_id, book_id, issue_date, due_date]):
        return jsonify({'error': 'All fields are required'}), 400

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    # 1. Check book exists
    cursor.execute("SELECT * FROM books WHERE id = %s", (book_id,))
    book = cursor.fetchone()
    if not book:
        cursor.close(); conn.close()
        return jsonify({'error': 'Book not found'}), 404

    # 2. Check quantity > 0
    if book['quantity'] <= 0:
        cursor.close(); conn.close()
        return jsonify({'error': 'Book is not available (out of stock)'}), 400

    # 3. Check member exists
    cursor.execute("SELECT * FROM members WHERE id = %s", (member_id,))
    member = cursor.fetchone()
    if not member:
        cursor.close(); conn.close()
        return jsonify({'error': 'Member not found'}), 404

    # 4. Insert issue record
    cursor.execute(
        "INSERT INTO issued_books (member_id, book_id, issue_date, due_date) VALUES (%s,%s,%s,%s)",
        (member_id, book_id, issue_date, due_date)
    )

    # 5. Reduce book quantity
    cursor.execute("UPDATE books SET quantity = quantity - 1 WHERE id = %s", (book_id,))

    conn.commit()
    cursor.close(); conn.close()
    return jsonify({'message': f'Book "{book["title"]}" issued to {member["name"]}!'}), 201


@app.route('/api/issue', methods=['GET'])
def get_issued_books():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT ib.id, m.name AS member_name, b.title AS book_title,
               ib.issue_date, ib.due_date
        FROM issued_books ib
        JOIN members m ON ib.member_id = m.id
        JOIN books   b ON ib.book_id   = b.id
        ORDER BY ib.id DESC
    """)
    records = cursor.fetchall()
    # Convert date objects to strings for JSON
    for r in records:
        r['issue_date'] = str(r['issue_date'])
        r['due_date']   = str(r['due_date'])
    cursor.close(); conn.close()
    return jsonify(records)


# ══════════════════════════════════════════════
if __name__ == '__main__':
    app.run(debug=True)
