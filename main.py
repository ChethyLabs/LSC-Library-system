import sqlite3
import os
import datetime

def main_menu():
    print("\n\nLittle Threatre Script Library System (Absolte Admin Mode) \n\n")
    print("1. Borrow")
    print("2. Return")
    print("3. Records")
    print("4. Add to Database")
    print("5. Delete from Database")
    print("6. Exit")
    choice = input("Select an option: ")
    if choice == '1':
        os.system('cls' if os.name == 'nt' else 'clear')
        print("Borrow Menu")
        borrow()
    elif choice == '2':
        os.system('cls' if os.name == 'nt' else 'clear')
        print("Return Menu")
        return_script()
        # Implement return functionality here
    elif choice == '3':
        os.system('cls' if os.name == 'nt' else 'clear')
        print("Records Menu")
        print("1. Current Loans")
        print("2. Overdue Loans")
        print("3. Script Loan History")
        print("4. Member Loan History")
        print("5. Available Scripts")
        print("6. Active Loans Summary")
        print("7. View Members")
        print("8. View Scripts")
        print("9. Back to Main Menu")
        sub_choice = input("Select an option: ")
        if sub_choice == '1':
            view_current_loans()
        elif sub_choice == '2':
            view_overdue_loans()
        elif sub_choice == '3':
            view_script_loan_history()
        elif sub_choice == '4':
            view_member_loan_history()
        elif sub_choice == '5':
            view_available_scripts()
        elif sub_choice == '6':
            view_active_loans_summary()
        elif sub_choice == '7':
            View_members()
        elif sub_choice == '8':
            view_scripts()
        elif sub_choice == '9':
            os.system('cls' if os.name == 'nt' else 'clear')
            return
        else:
            print("Invalid choice, returning to main menu.")
    elif choice == '4':
        os.system('cls' if os.name == 'nt' else 'clear')
        print("Add to Database Menu")
        print("1. Add Member")
        print("2. Add Script")
        print("3. Back to Main Menu")
        sub_choice = input("Select an option: ")
        if sub_choice == '1':
            Add_member()
        elif sub_choice == '2':
            add_script()
        elif sub_choice == '3':
            os.system('cls' if os.name == 'nt' else 'clear')
            return
        else:
            print("Invalid choice, returning to main menu.")
    elif choice == '5':
        os.system('cls' if os.name == 'nt' else 'clear')
        print("Delete from Database Menu")
        print("1. View Members")
        print("2. View Scripts")
        sub_choice = input("Select an option: ")
        if sub_choice == '1':
            View_members()
        elif sub_choice == '2':
            view_scripts()
        else:
            print("Invalid choice, returning to main menu.")
    elif choice == '6':
        print("Exiting the program.")
        exit()
    else:
        print("Invalid choice, please try again.")


def db_init():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()

    # Create tables

    #                                     ---- Tables ----
    # Members table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS members (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            grade TEXT NOT NULL,
            phone TEXT NOT NULL
        )
    ''')

    # Scripts table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS scripts (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            author TEXT NOT NULL
        )
    ''')

    # Borrow Records table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS borrow_records (
            loan_id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
            member_id TEXT NOT NULL,
            script_id TEXT NOT NULL,
            borrowed_date TEXT NOT NULL,
            expected_return_date TEXT NOT NULL,
            return_date TEXT,
            FOREIGN KEY (member_id) REFERENCES members(id),
            FOREIGN KEY (script_id) REFERENCES scripts(id)
        )
    ''')

    # ---- Views ----

    # 1. Current Loans (not yet returned)
    cursor.execute('''
        CREATE VIEW IF NOT EXISTS current_loans AS
        SELECT loan_id, member_id, script_id, borrowed_date, expected_return_date
        FROM borrow_records
        WHERE return_date IS NULL
    ''')

    # 2. Overdue Loans
    cursor.execute('''
        CREATE VIEW IF NOT EXISTS overdue_loans AS
        SELECT loan_id, member_id, script_id, borrowed_date, expected_return_date,
        CAST(julianday('now') - julianday(expected_return_date) AS INTEGER) AS days_overdue
        FROM borrow_records
        WHERE return_date IS NULL
        AND DATE(expected_return_date) < DATE('now');
    ''')

    # 3. Script Loan History
    cursor.execute('''
        CREATE VIEW IF NOT EXISTS script_loan_history AS
        SELECT b.script_id, s.title, b.member_id, m.name AS member_name,
               b.borrowed_date, b.expected_return_date, b.return_date
        FROM borrow_records b
        JOIN scripts s ON b.script_id = s.id
        JOIN members m ON b.member_id = m.id
    ''')

    # 4. Member Loan History
    cursor.execute('''
        CREATE VIEW IF NOT EXISTS member_loan_history AS
        SELECT b.member_id, m.name, b.script_id, s.title,
               b.borrowed_date, b.expected_return_date, b.return_date
        FROM borrow_records b
        JOIN members m ON b.member_id = m.id
        JOIN scripts s ON b.script_id = s.id
    ''')

    # 5. Available Scripts (at least one copy not borrowed)
    cursor.execute('''
        CREATE VIEW IF NOT EXISTS available_scripts AS
        SELECT id, title, author
        FROM scripts
        WHERE id NOT IN (
            SELECT script_id
            FROM borrow_records
            WHERE return_date IS NULL
        )
    ''')

    # 6. Active Loans Summary (count per member)
    cursor.execute('''
        CREATE VIEW IF NOT EXISTS active_loans_summary AS
        SELECT member_id, COUNT(*) AS active_loans
        FROM borrow_records
        WHERE return_date IS NULL
        GROUP BY member_id
    ''')

    conn.commit()
    conn.close()
    print("Database initialized with tables and views.")

def Add_member():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    
    member_id = input("Enter Member ID: ")
    name = input("Enter Member Name: ")
    grade = input("Enter Member Grade: ")
    phone = input("Enter Member Phone: ")


    try:
        cursor.execute('INSERT INTO members (id, name, grade, phone) VALUES (?, ?, ?, ?)', 
                       (member_id, name, grade, phone))
    except conn.Error as e:
        if 'UNIQUE constraint failed' in str(e):
            print("Error: Member ID already exists.")
        else:
            print("Database error:", e)
    else:
        print("\n \n -----------------------Member added successfully.----------------------- \n \n")
            
    

    conn.commit()
    conn.close()
    
def add_script():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    
    script_id = input("Enter Script ID: ")
    title = input("Enter Script Title: ")
    author = input("Enter Script Author: ")
    try:
        cursor.execute('INSERT INTO scripts (id, title, author) VALUES (?, ?, ?)', 
                       (script_id, title, author))
    except conn.Error as e:
        if 'UNIQUE constraint failed' in str(e):
            print("Error: Script ID already exists.")
        else:
            print("Database error:", e)
    else:
        print("\n \n -----------------------Script added successfully.----------------------- \n \n")

    conn.commit()
    conn.close()

def View_members():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM members')
    members = cursor.fetchall()
    print("Members List:")
    for member in members:
        print(member)
    conn.close()

def view_scripts():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM scripts')
    scripts = cursor.fetchall()
    print("Scripts List:")
    for script in scripts:
        print(script)
    conn.close()

def borrow():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()

    member_id = input("Enter Member ID: ")
    script_id = input("Enter Script ID: ")
    borrowed_date = input("Enter Borrowed Date (YYYY-MM-DD): ")
    expected_return_date = input("Enter Expected Return Date (YYYY-MM-DD): ")

    memberValid = cursor.execute('SELECT * FROM members WHERE id = ?', (member_id,)).fetchone()
    scriptValid = cursor.execute('SELECT * FROM scripts WHERE id = ?', (script_id,)).fetchone()
    if not memberValid:
        print("Error: Member ID does not exist.")
        conn.close()
        borrow()  # Prompt again for valid member ID
        return
    if not scriptValid:
        print("Error: Script ID does not exist.")
        conn.close()
        borrow()  # Prompt again for valid script ID
        return

    tdy = datetime.date.today()
    try:
        datetime.datetime.strptime(borrowed_date, '%Y-%m-%d')
        datetime.datetime.strptime(expected_return_date, '%Y-%m-%d')
    except ValueError:
        print("Error: Incorrect date format, should be YYYY-MM-DD.")
        conn.close()
        borrow()
        return
    
    datetime_borrowed = datetime.datetime.strptime(borrowed_date, '%Y-%m-%d').date()
    datetime_expected_return = datetime.datetime.strptime(expected_return_date, '%Y-%m-%d').date()

    if datetime_expected_return <= datetime_borrowed or datetime_borrowed > tdy:
        print("Error: Invalid borrowed or expected return date.")
        conn.close()
        borrow()
        return
        # Check if the script is already borrowed and not yet returned
    existing_loan = cursor.execute('SELECT * FROM borrow_records WHERE script_id = ? AND return_date IS NULL', (script_id,)).fetchone()
    if existing_loan:
        print("Error: Script is already borrowed and not yet returned.")
        conn.close()
        return

    # Insert the borrow record
    try:
        cursor.execute('INSERT INTO borrow_records (member_id, script_id, borrowed_date, expected_return_date) VALUES (?, ?, ?, ?)', 
                       (member_id, script_id, datetime_borrowed, datetime_expected_return))
    except conn.Error as e:
        if 'UNIQUE constraint failed' in str(e):
            print("Error: Loan ID already exists.")
        else:
            print("Database error:", e)
    else:
        print("\n \n -----------------------Borrow record added successfully.----------------------- \n \n")

    conn.commit()
    conn.close()

def return_script():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    
    script_id = input("Enter Script ID to return: ")
    return_date = input("Enter Return Date (YYYY-MM-DD): ")

    cursor.execute('SELECT * FROM borrow_records WHERE script_id = ? AND return_date IS NULL', (script_id,))
    record = cursor.fetchone()
    if record:
        cursor.execute('UPDATE borrow_records SET return_date = ? WHERE script_id = ?', (return_date, script_id))
        conn.commit()
        print("\n \n -----------------------Script returned successfully.----------------------- \n \n")
    else:
        print("Error: No active loan found with the provided Script ID.")

    conn.close()

def view_current_loans():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM current_loans')
    loans = cursor.fetchall()
    print("Current Loans:")
    for loan in loans:
        print(loan)
    conn.close()

def view_overdue_loans():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM overdue_loans')
    loans = cursor.fetchall()
    print("Overdue Loans:")
    for loan in loans:
        print(loan)
    conn.close()

def view_script_loan_history():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM script_loan_history')
    history = cursor.fetchall()
    print("Script Loan History:")
    for record in history:
        print(record)
    conn.close()

def view_member_loan_history():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM member_loan_history')
    history = cursor.fetchall()
    print("Member Loan History:")
    for record in history:
        print(record)
    conn.close()

def view_available_scripts():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM available_scripts')
    scripts = cursor.fetchall()
    print("Available Scripts:")
    for script in scripts:
        print(script)
    conn.close()

def view_active_loans_summary():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM active_loans_summary')
    summary = cursor.fetchall()
    print("Active Loans Summary:")
    for record in summary:
        print(record)
    conn.close()

if __name__ == "__main__":
    db_init()
    while True:
        main_menu()