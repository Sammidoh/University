-- database_schema.sql
-- Create database
CREATE DATABASE IF NOT EXISTS sammidoh_university;
USE sammidoh_university;

-- Schools table
CREATE TABLE schools (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL
);

-- Courses table
CREATE TABLE courses (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    school_id INT NOT NULL,
    min_requirements TEXT,
    cost_kes DECIMAL(12,2),
    FOREIGN KEY (school_id) REFERENCES schools(id)
);

-- Students table
CREATE TABLE students (
    id INT PRIMARY KEY AUTO_INCREMENT,
    reg_no VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    course_id INT,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (course_id) REFERENCES courses(id)
);

-- Staff table
CREATE TABLE staff (
    id INT PRIMARY KEY AUTO_INCREMENT,
    unique_number VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    password_hash VARCHAR(255) NOT NULL
);

-- Results table
CREATE TABLE results (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL,
    subject_name VARCHAR(100) NOT NULL,
    grade VARCHAR(5),
    semester VARCHAR(20),
    FOREIGN KEY (student_id) REFERENCES students(id)
);

-- Fees transactions table
CREATE TABLE fees_transactions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL,
    amount DECIMAL(12,2) NOT NULL,
    transaction_date DATETIME NOT NULL,
    type ENUM('payment', 'charge') NOT NULL,
    description TEXT,
    FOREIGN KEY (student_id) REFERENCES students(id)
);

-- Hostel bookings table
CREATE TABLE hostel_bookings (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL,
    hostel_name VARCHAR(100) NOT NULL,
    booking_date DATETIME NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    rent_amount DECIMAL(12,2),
    semester VARCHAR(20),
    FOREIGN KEY (student_id) REFERENCES students(id)
);

-- Staff attendance table
CREATE TABLE staff_attendance (
    id INT PRIMARY KEY AUTO_INCREMENT,
    staff_id INT NOT NULL,
    login_time DATETIME NOT NULL,
    logout_time DATETIME,
    FOREIGN KEY (staff_id) REFERENCES staff(id)
);

-- Insert sample data
-- Schools
INSERT INTO schools (name) VALUES
('School of Health Sciences'),
('School of Pure and Applied Sciences'),
('School of Business');

-- Courses for Health Sciences
INSERT INTO courses (name, school_id, min_requirements, cost_kes) VALUES
('Nursing', 1, 'KCSE Mean Grade C+ (Plus) with C+ in Biology, Chemistry, English/Kiswahili', 180000),
('Population Health', 1, 'KCSE Mean Grade C+ (Plus) with C in Biology and English', 150000),
('Health Records', 1, 'KCSE Mean Grade C (Plain) with C in English and Mathematics', 120000);

-- Courses for Pure and Applied Sciences
INSERT INTO courses (name, school_id, min_requirements, cost_kes) VALUES
('Computer Science', 2, 'KCSE Mean Grade C+ (Plus) with C+ in Mathematics and English', 135000),
('Mathematics and Computer Science', 2, 'KCSE Mean Grade C+ (Plus) with B- in Mathematics', 130000),
('Information Technology', 2, 'KCSE Mean Grade C+ (Plus) with C+ in Mathematics and English', 125000),
('Statistics and Programming', 2, 'KCSE Mean Grade C+ (Plus) with C+ in Mathematics', 128000);

-- Courses for Business
INSERT INTO courses (name, school_id, min_requirements, cost_kes) VALUES
('Commerce', 3, 'KCSE Mean Grade C+ (Plus) with C+ in English and Mathematics', 110000),
('Accounting', 3, 'KCSE Mean Grade C+ (Plus) with C+ in Mathematics and English', 115000),
('Economics and Statistics', 3, 'KCSE Mean Grade C+ (Plus) with C+ in Mathematics', 112000),
('Economics and Finance', 3, 'KCSE Mean Grade C+ (Plus) with C+ in Mathematics and English', 118000);

-- Sample Student (Password: student123)
INSERT INTO students (reg_no, name, email, course_id, password_hash) VALUES
('S001', 'Sam Ngige', 'sam.ngige@sammidoh.ac.ke', 5, '$2b$12$qZcH1yOx3YlE4zF5xG6hIuN8rV7wX9yZ0aB1cD2eF3gH4iJ5kL6mN7oP8qR');

-- Sample Staff (Password: staff123)
INSERT INTO staff (unique_number, name, password_hash) VALUES
('STF001', 'Dr. Samuel Maina', '$2b$12$rT4uV6wX8yZ0aB2cD4eF6gH8iJ0kL2mN4oP6qR8sT0uV2wX4yZ6aB8cD0eF');

-- Sample Results for Student S001
INSERT INTO results (student_id, subject_name, grade, semester) VALUES
(1, 'Data Structures and Algorithms', 'A', 'Year 1 Semester 1'),
(1, 'Database Systems', 'B+', 'Year 1 Semester 1'),
(1, 'Programming Fundamentals', 'A-', 'Year 1 Semester 1'),
(1, 'Web Development', 'A', 'Year 1 Semester 2'),
(1, 'Computer Networks', 'B+', 'Year 1 Semester 2');

-- Sample Fee Charge (Tuition)
INSERT INTO fees_transactions (student_id, amount, transaction_date, type, description) VALUES
(1, 135000, '2024-08-15 10:00:00', 'charge', 'Semester 1 Tuition Fee - Computer Science');

-- Sample Payment
INSERT INTO fees_transactions (student_id, amount, transaction_date, type, description) VALUES
(1, 50000, '2024-09-01 14:30:00', 'payment', 'Partial Fee Payment');