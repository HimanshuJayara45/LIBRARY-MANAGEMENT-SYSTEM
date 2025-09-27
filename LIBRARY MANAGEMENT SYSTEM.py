import mysql.connector
from collections import deque

def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="7906460043",
        database="library_db"
    )

returned_stack = []
issued_queue = deque()

def login():
    username = input("Username: ")
    password = input("Password: ")
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
    user = cursor.fetchone()
    conn.close()
    if user:
        print(f" Welcome, {username}!")
        return True
    else:
        print(" Invalid credentials.")
        return False

def register():
    username = input("Choose username: ")
    password = input("Choose password: ")
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
        conn.commit()
        print("✅ Registration successful.")
    except mysql.connector.errors.IntegrityError:
        print("⚠️ Username already exists.")
    conn.close()

def add_book(title, author):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO books (title, author, status) VALUES (%s, %s, 'available')", (title, author))
    conn.commit()
    conn.close()
    print(f"✅ Book '{title}' added successfully.")

def issue_book():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books WHERE status='available' LIMIT 1")
    book = cursor.fetchone()
    if book:
        cursor.execute("UPDATE books SET status='issued' WHERE id=%s", (book[0],))
        conn.commit()
        issued_queue.append(book)
        print(f"📕 Book '{book[1]}' issued.")
    else:
        print("❌ No available books.")
    conn.close()

def return_book():
    if issued_queue:
        book = issued_queue.popleft()
        returned_stack.append(book)
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE books SET status='available' WHERE id=%s", (book[0],))
        conn.commit()
        conn.close()
        print(f" Book '{book[1]}' returned.")
    else:
        print(" No books to return.")

def display_returned(index=0):
    if index < len(returned_stack):
        book = returned_stack[index]
        print(f"{index+1}. {book[1]} by {book[2]}")
        display_returned(index + 1)

def display_all_books():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books")
    books = cursor.fetchall()
    if books:
        print("\n All Books:")
        for book in books:
            print(f"{book[0]}. {book[1]} by {book[2]} | Status: {book[3]}")
    else:
        print(" No books found.")
    conn.close()

def search_book():
    keyword = input("Enter title or author to search: ")
    conn = connect_db()
    cursor = conn.cursor()
    query = "SELECT * FROM books WHERE title LIKE %s OR author LIKE %s"
    cursor.execute(query, (f"%{keyword}%", f"%{keyword}%"))
    results = cursor.fetchall()
    if results:
        print("\n🔎 Search Results:")
        for book in results:
            print(f"{book[0]}. {book[1]} by {book[2]} | Status: {book[3]}")
    else:
        print("📭 No matching books found.")
    conn.close()

def delete_book():
    book_id = input("Enter book ID to delete: ")
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books WHERE id=%s", (book_id,))
    book = cursor.fetchone()
    if book:
        cursor.execute("DELETE FROM books WHERE id=%s", (book_id,))
        conn.commit()
        print(f"Book '{book[1]}' deleted.")
    else:
        print("Book not found.")
    conn.close()

def menu():
    print("Login Required")
    print("1. Login")
    print("2. Register")
    choice = input("Enter choice: ")
    if choice == '1':
        if not login():
            return
    elif choice == '2':
        register()
        if not login():
            return
    else:
        print(" Invalid choice.")
        return

    while True:
        print("\n--- Library Menu ---")
        print("1. Add Book")
        print("2. Issue Book")
        print("3. Return Book")
        print("4. View Returned Books")
        print("5. View All Books")
        print("6. Search Book")
        print("7. Delete Book")
        print("8. Exit")
        choice = input("Enter your choice: ")

        if choice == '1':
            title = input("Enter book title: ")
            author = input("Enter author name: ")
            add_book(title, author)
        elif choice == '2':
            issue_book()
        elif choice == '3':
            return_book()
        elif choice == '4':
            print("\n📦 Returned Books:")
            display_returned()
        elif choice == '5':
            display_all_books()
        elif choice == '6':
            search_book()
        elif choice == '7':
            delete_book()
        elif choice == '8':
            print(" Goodbye!")
            break
        else:
            print(" Invalid choice. Try again.")

menu()
