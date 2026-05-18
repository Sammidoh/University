# app.py
import os
import bcrypt
import pymysql
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify

app = Flask(__name__)
app.secret_key = 'sammidoh_university_secret_key_2024'

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '@Sammidoh.com',  # Change to your MySQL password
    'database': 'sammidoh_university',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db_connection():
    return pymysql.connect(**DB_CONFIG)

# ---------- Helper Functions ----------
def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def check_password(password, hashed):
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def get_student_balance(student_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(CASE WHEN type='charge' THEN amount ELSE 0 END) as total_charges, SUM(CASE WHEN type='payment' THEN amount ELSE 0 END) as total_payments FROM fees_transactions WHERE student_id = %s", (student_id,))
    result = cursor.fetchone()
    conn.close()
    total_charges = result['total_charges'] or 0
    total_payments = result['total_payments'] or 0
    return total_charges - total_payments
# Add this after DB_CONFIG and before @app.route('/')
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create tables if they don't exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS schools (
            id INT PRIMARY KEY AUTO_INCREMENT,
            name VARCHAR(100) NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INT PRIMARY KEY AUTO_INCREMENT,
            name VARCHAR(100) NOT NULL,
            school_id INT NOT NULL,
            min_requirements TEXT,
            cost_kes DECIMAL(12,2),
            FOREIGN KEY (school_id) REFERENCES schools(id)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INT PRIMARY KEY AUTO_INCREMENT,
            reg_no VARCHAR(20) UNIQUE NOT NULL,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100),
            course_id INT,
            password_hash VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (course_id) REFERENCES courses(id)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS staff (
            id INT PRIMARY KEY AUTO_INCREMENT,
            unique_number VARCHAR(20) UNIQUE NOT NULL,
            name VARCHAR(100) NOT NULL,
            password_hash VARCHAR(255) NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INT PRIMARY KEY AUTO_INCREMENT,
            student_id INT NOT NULL,
            subject_name VARCHAR(100) NOT NULL,
            grade VARCHAR(5),
            semester VARCHAR(20),
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fees_transactions (
            id INT PRIMARY KEY AUTO_INCREMENT,
            student_id INT NOT NULL,
            amount DECIMAL(12,2) NOT NULL,
            transaction_date DATETIME NOT NULL,
            type ENUM('payment', 'charge') NOT NULL,
            description TEXT,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS hostel_bookings (
            id INT PRIMARY KEY AUTO_INCREMENT,
            student_id INT NOT NULL,
            hostel_name VARCHAR(100) NOT NULL,
            booking_date DATETIME NOT NULL,
            status VARCHAR(20) DEFAULT 'active',
            rent_amount DECIMAL(12,2),
            semester VARCHAR(20),
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS staff_attendance (
            id INT PRIMARY KEY AUTO_INCREMENT,
            staff_id INT NOT NULL,
            login_time DATETIME NOT NULL,
            logout_time DATETIME,
            FOREIGN KEY (staff_id) REFERENCES staff(id)
        )
    """)
    
    # Check if schools table is empty, then insert data
    cursor.execute("SELECT COUNT(*) as count FROM schools")
    if cursor.fetchone()['count'] == 0:
        # Insert schools
        cursor.execute("INSERT INTO schools (name) VALUES ('School of Health Sciences'), ('School of Pure and Applied Sciences'), ('School of Business')")
        
        # Insert courses
        cursor.execute("""
            INSERT INTO courses (name, school_id, min_requirements, cost_kes) VALUES
            ('Nursing', 1, 'KCSE Mean Grade C+ (Plus) with C+ in Biology, Chemistry, English/Kiswahili', 180000),
            ('Population Health', 1, 'KCSE Mean Grade C+ (Plus) with C in Biology and English', 150000),
            ('Health Records', 1, 'KCSE Mean Grade C (Plain) with C in English and Mathematics', 120000),
            ('Computer Science', 2, 'KCSE Mean Grade C+ (Plus) with C+ in Mathematics and English', 135000),
            ('Mathematics and Computer Science', 2, 'KCSE Mean Grade C+ (Plus) with B- in Mathematics', 130000),
            ('Information Technology', 2, 'KCSE Mean Grade C+ (Plus) with C+ in Mathematics and English', 125000),
            ('Statistics and Programming', 2, 'KCSE Mean Grade C+ (Plus) with C+ in Mathematics', 128000),
            ('Commerce', 3, 'KCSE Mean Grade C+ (Plus) with C+ in English and Mathematics', 110000),
            ('Accounting', 3, 'KCSE Mean Grade C+ (Plus) with C+ in Mathematics and English', 115000),
            ('Economics and Statistics', 3, 'KCSE Mean Grade C+ (Plus) with C+ in Mathematics', 112000),
            ('Economics and Finance', 3, 'KCSE Mean Grade C+ (Plus) with C+ in Mathematics and English', 118000)
        """)
        
        # Insert sample student (password: student123)
        hashed_student = bcrypt.hashpw('student123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cursor.execute("""
            INSERT INTO students (reg_no, name, email, course_id, password_hash) VALUES
            ('S001', 'Sam Ngige', 'sam.ngige@sammidoh.ac.ke', 5, %s)
        """, (hashed_student,))
        
        # Insert sample staff (password: staff123)
        hashed_staff = bcrypt.hashpw('staff123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cursor.execute("""
            INSERT INTO staff (unique_number, name, password_hash) VALUES
            ('STF001', 'Dr. Samuel Maina', %s)
        """, (hashed_staff,))
        
        # Sample results
        cursor.execute("SELECT id FROM students WHERE reg_no = 'S001'")
        student_id = cursor.fetchone()['id']
        cursor.execute("""
            INSERT INTO results (student_id, subject_name, grade, semester) VALUES
            (%s, 'Data Structures and Algorithms', 'A', 'Year 1 Semester 1'),
            (%s, 'Database Systems', 'B+', 'Year 1 Semester 1'),
            (%s, 'Programming Fundamentals', 'A-', 'Year 1 Semester 1'),
            (%s, 'Web Development', 'A', 'Year 1 Semester 2'),
            (%s, 'Computer Networks', 'B+', 'Year 1 Semester 2')
        """, (student_id, student_id, student_id, student_id, student_id))
        
        # Sample fee charge
        cursor.execute("""
            INSERT INTO fees_transactions (student_id, amount, transaction_date, type, description) VALUES
            (%s, 135000, NOW(), 'charge', 'Semester 1 Tuition Fee - Computer Science')
        """, (student_id,))
    
    conn.commit()
    conn.close()

# Call init_db() before running the app
init_db()
# ---------- Routes ----------
@app.route('/')
def index():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.id as school_id, s.name as school_name, c.id as course_id, c.name as course_name, 
               c.min_requirements, c.cost_kes
        FROM schools s
        JOIN courses c ON s.id = c.school_id
        ORDER BY s.id, c.name
    """)
    courses_data = cursor.fetchall()
    conn.close()
    
    schools = {}
    for row in courses_data:
        school_name = row['school_name']
        if school_name not in schools:
            schools[school_name] = []
        schools[school_name].append({
            'name': row['course_name'],
            'requirements': row['min_requirements'],
            'cost': row['cost_kes']
        })
    return render_template('index.html', schools=schools)

@app.route('/courses')
def courses():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.name as school_name, c.name as course_name, c.min_requirements, c.cost_kes
        FROM schools s
        JOIN courses c ON s.id = c.school_id
        ORDER BY s.name, c.name
    """)
    courses_list = cursor.fetchall()
    conn.close()
    return render_template('courses.html', courses=courses_list)

@app.route('/contacts')
def contacts():
    return render_template('contacts.html')

# ---------- Student Portal ----------
@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        reg_no = request.form['reg_no']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students WHERE reg_no = %s", (reg_no,))
        student = cursor.fetchone()
        conn.close()
        
        if student and check_password(password, student['password_hash']):
            session['student_id'] = student['id']
            session['student_name'] = student['name']
            session['reg_no'] = student['reg_no']
            flash('Login successful!', 'success')
            return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid registration number or password', 'danger')
    return render_template('student_login.html')

@app.route('/student/dashboard')
def student_dashboard():
    if 'student_id' not in session:
        flash('Please login first', 'warning')
        return redirect(url_for('student_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.*, c.name as course_name 
        FROM students s
        JOIN courses c ON s.course_id = c.id
        WHERE s.id = %s
    """, (session['student_id'],))
    student = cursor.fetchone()
    conn.close()
    
    balance = get_student_balance(session['student_id'])
    return render_template('student_dashboard.html', student=student, balance=balance)

@app.route('/student/results')
def student_results():
    if 'student_id' not in session:
        flash('Please login first', 'warning')
        return redirect(url_for('student_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM results WHERE student_id = %s ORDER BY semester DESC, subject_name", (session['student_id'],))
    results = cursor.fetchall()
    conn.close()
    return render_template('student_results.html', results=results)

@app.route('/student/pay_fees', methods=['GET', 'POST'])
def student_pay_fees():
    if 'student_id' not in session:
        flash('Please login first', 'warning')
        return redirect(url_for('student_login'))
    
    if request.method == 'POST':
        amount = float(request.form['amount'])
        description = request.form.get('description', 'Fee payment')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO fees_transactions (student_id, amount, transaction_date, type, description)
            VALUES (%s, %s, NOW(), 'payment', %s)
        """, (session['student_id'], amount, description))
        conn.commit()
        conn.close()
        flash(f'Payment of KES {amount:,.2f} recorded successfully!', 'success')
        return redirect(url_for('student_financial_statement'))
    
    return render_template('student_pay_fees.html')

@app.route('/student/rent_hostels', methods=['GET', 'POST'])
def student_rent_hostels():
    if 'student_id' not in session:
        flash('Please login first', 'warning')
        return redirect(url_for('student_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get existing active booking
    cursor.execute("SELECT * FROM hostel_bookings WHERE student_id = %s AND status = 'active'", (session['student_id'],))
    existing_booking = cursor.fetchone()
    
    if request.method == 'POST':
        if existing_booking:
            flash('You already have an active hostel booking', 'warning')
        else:
            hostel_name = request.form['hostel_name']
            rent_amount = float(request.form['rent_amount'])
            semester = request.form['semester']
            
            # Create booking
            cursor.execute("""
                INSERT INTO hostel_bookings (student_id, hostel_name, booking_date, status, rent_amount, semester)
                VALUES (%s, %s, NOW(), 'active', %s, %s)
            """, (session['student_id'], hostel_name, rent_amount, semester))
            
            # Add charge transaction
            cursor.execute("""
                INSERT INTO fees_transactions (student_id, amount, transaction_date, type, description)
                VALUES (%s, %s, NOW(), 'charge', %s)
            """, (session['student_id'], rent_amount, f'Hostel fee - {hostel_name} - {semester}'))
            
            conn.commit()
            flash(f'Successfully booked {hostel_name}! Rent of KES {rent_amount:,.2f} added to your statement.', 'success')
            return redirect(url_for('student_financial_statement'))
    
    # Available hostels list
    hostels = [
        {'name': 'Sammidoh Main Hostel', 'rent': 25000},
        {'name': 'Unity Hall', 'rent': 22000},
        {'name': 'Peace Residences', 'rent': 28000},
        {'name': 'Academic Heights', 'rent': 30000}
    ]
    conn.close()
    return render_template('student_rent_hostels.html', hostels=hostels, existing_booking=existing_booking)

@app.route('/student/financial_statement')
def student_financial_statement():
    if 'student_id' not in session:
        flash('Please login first', 'warning')
        return redirect(url_for('student_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM fees_transactions 
        WHERE student_id = %s 
        ORDER BY transaction_date DESC
    """, (session['student_id'],))
    transactions = cursor.fetchall()
    conn.close()
    
    balance = get_student_balance(session['student_id'])
    total_paid = sum(t['amount'] for t in transactions if t['type'] == 'payment')
    total_charges = sum(t['amount'] for t in transactions if t['type'] == 'charge')
    
    return render_template('student_financial.html', transactions=transactions, balance=balance, total_paid=total_paid, total_charges=total_charges)

@app.route('/student/logout')
def student_logout():
    session.clear()
    flash('Logged out successfully', 'info')
    return redirect(url_for('index'))

# ---------- Staff Portal ----------
@app.route('/staff/login', methods=['GET', 'POST'])
def staff_login():
    if request.method == 'POST':
        unique_number = request.form['unique_number']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM staff WHERE unique_number = %s", (unique_number,))
        staff = cursor.fetchone()
        conn.close()
        
        if staff and check_password(password, staff['password_hash']):
            session['staff_id'] = staff['id']
            session['staff_name'] = staff['name']
            session['unique_number'] = staff['unique_number']
            
            # Record login attendance
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO staff_attendance (staff_id, login_time, logout_time)
                VALUES (%s, NOW(), NULL)
            """, (staff['id'],))
            conn.commit()
            session['attendance_id'] = cursor.lastrowid
            conn.close()
            
            flash('Welcome to staff portal! Clocked in successfully.', 'success')
            return redirect(url_for('staff_dashboard'))
        else:
            flash('Invalid unique number or password', 'danger')
    return render_template('staff_login.html')

@app.route('/staff/dashboard')
def staff_dashboard():
    if 'staff_id' not in session:
        flash('Please login first', 'warning')
        return redirect(url_for('staff_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get today's attendance record
    cursor.execute("""
        SELECT * FROM staff_attendance 
        WHERE staff_id = %s AND DATE(login_time) = CURDATE()
        ORDER BY login_time DESC LIMIT 1
    """, (session['staff_id'],))
    current_attendance = cursor.fetchone()
    
    # Get attendance history
    cursor.execute("""
        SELECT * FROM staff_attendance 
        WHERE staff_id = %s 
        ORDER BY login_time DESC
    """, (session['staff_id'],))
    attendance_history = cursor.fetchall()
    
    conn.close()
    return render_template('staff_dashboard.html', staff=session, current_attendance=current_attendance, attendance_history=attendance_history)

@app.route('/staff/clock_out')
def staff_clock_out():
    if 'staff_id' not in session:
        flash('Please login first', 'warning')
        return redirect(url_for('staff_login'))
    
    if 'attendance_id' in session:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE staff_attendance 
            SET logout_time = NOW() 
            WHERE id = %s AND logout_time IS NULL
        """, (session['attendance_id'],))
        conn.commit()
        conn.close()
        flash('Clocked out successfully!', 'success')
        session.pop('attendance_id', None)
    else:
        flash('No active clock-in record found', 'warning')
    
    return redirect(url_for('staff_dashboard'))

@app.route('/staff/logout')
def staff_logout():
    # Clock out if not already clocked out
    if 'attendance_id' in session:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE staff_attendance 
            SET logout_time = NOW() 
            WHERE id = %s AND logout_time IS NULL
        """, (session['attendance_id'],))
        conn.commit()
        conn.close()
    
    session.clear()
    flash('Logged out from staff portal', 'info')
    return redirect(url_for('index'))

# ---------- Error Handlers ----------
@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)