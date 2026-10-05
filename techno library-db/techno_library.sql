CREATE DATABASE techno_library;

-- USERS
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL
);

-- BOOKS
CREATE TABLE books (
    book_id SERIAL PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    author VARCHAR(100) NOT NULL,
    category VARCHAR(100),
    quantity INT DEFAULT 1
);

-- TRANSACTIONS
CREATE TABLE transactions (
    transaction_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id),
    book_id INT REFERENCES books(book_id),
    issue_date DATE,
    return_date DATE,
    status VARCHAR(20) DEFAULT 'issued'
);

-- SAMPLE USERS
INSERT INTO users (name, email, password, role) VALUES
('Admin', 'admin@gmail.com', '1234', 'admin'),
('Debopriya', 'debo@gmail.com', '1234', 'student'),
('Teacher', 'teacher@gmail.com', '1234', 'teacher');

-- SAMPLE BOOKS
INSERT INTO books (title, author, category, quantity) VALUES
('The Alchemist', 'Paulo Coelho', 'Fiction', 5),
('Clean Code', 'Robert Martin', 'Programming', 3),
('Harry Potter', 'J.K. Rowling', 'Fantasy', 4);