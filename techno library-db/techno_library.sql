CREATE DATABASE IF NOT EXISTS techno_library;
USE techno_library;

-- USERS
CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL
);

-- BOOKS
CREATE TABLE books (
    book_id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(150) NOT NULL,
    author VARCHAR(100) NOT NULL,
    isbn VARCHAR(30) NOT NULL UNIQUE,
    category VARCHAR(100) NOT NULL,
    quantity INT NOT NULL DEFAULT 1
);

-- TRANSACTIONS
CREATE TABLE transactions (
    transaction_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    book_id INT NOT NULL,
    issue_date DATE NOT NULL,
    due_date DATE NOT NULL,
    return_date DATE,
    status VARCHAR(20) DEFAULT 'issued'
    ,FOREIGN KEY (user_id) REFERENCES users(user_id)
    ,FOREIGN KEY (book_id) REFERENCES books(book_id)
);

-- SAMPLE USERS
INSERT INTO users (name, email, password, role) VALUES
('Admin', 'admin@gmail.com', '1234', 'admin'),
('Debopriya', 'debo@gmail.com', '1234', 'student'),
('Teacher', 'teacher@gmail.com', '1234', 'teacher');

-- SAMPLE BOOKS
INSERT INTO books (title, author, isbn, category, quantity) VALUES
('The Alchemist', 'Paulo Coelho', '9780062315007', 'Fiction', 5),
('Clean Code', 'Robert Martin', '9780132350884', 'Programming', 3),
('Harry Potter', 'J.K. Rowling', '9780747532699', 'Fantasy', 4);