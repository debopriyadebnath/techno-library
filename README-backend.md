# TECHNO Library backend

This is a small PHP + MySQL backend. It does not use a framework, so each file has one job.

## 1. Install XAMPP on Windows

XAMPP is the easiest option because it includes PHP, Apache, MySQL, and phpMyAdmin.

1. Download XAMPP from `https://www.apachefriends.org/`.
2. Install it with **Apache**, **MySQL**, and **phpMyAdmin** selected.
3. Open **XAMPP Control Panel**.
4. Click **Start** beside Apache.
5. Click **Start** beside MySQL.

Both services must show a green running status.

## 2. Put the project in XAMPP

Copy the whole project folder into:

```text
C:\xampp\htdocs\
```

It is easier to rename the copied folder to `techno-library`, so the final location is:

```text
C:\xampp\htdocs\techno-library\index.html
```

Do not open the HTML file by double-clicking it. Apache must open it.

## 3. Create the database

1. Open `http://localhost/phpmyadmin` in your browser.
2. Click **Import**.
3. Choose `techno library-db/techno_library.sql` from the project.
4. Click **Import** or **Go** at the bottom.
5. Confirm that the `techno_library` database appears on the left.

The SQL file creates the tables and adds the demo users and books automatically.

## 4. Open the website

Open this address:

```text
http://localhost/techno-library/index.html
```

Use these accounts:

- Student: `debo@gmail.com` / `1234`
- Teacher: `teacher@gmail.com` / `1234`

## 5. If MySQL has a password

XAMPP normally uses the `root` user with an empty password. If you created a MySQL password, open `backend/config.php` and change:

```php
const DB_PASSWORD = '';
```

to your MySQL password.

## Optional: run without Apache

This alternative requires PHP to be installed and available in the terminal. Open PowerShell inside the project folder and run:

```text
php -S localhost:8000
```

Then open `http://localhost:8000/index.html`. MySQL must still be running.

## Demo accounts

- Student: `debo@gmail.com` / `1234`
- Teacher: `teacher@gmail.com` / `1234`

## Backend files

- `backend/config.php`: database settings and sessions
- `backend/database.php`: one reusable PDO connection
- `backend/login.php`: checks a user and starts a session
- `backend/add-book.php`: saves a teacher's new book
- `backend/books.php`: returns books as JSON for the frontend
- `backend/my-books.php`: returns the logged-in student's books
- `backend/issued-books.php`: returns all currently issued books for a teacher
- `backend/students.php`: returns students and their issued-book count
- `backend/stats.php`: returns dashboard numbers
- `backend/issue-book.php`: gives a book to the logged-in student
- `backend/return-book.php`: marks a student's book as returned
- `backend/logout.php`: ends the session

The sample passwords are plain text only to keep this beginner project easy to follow. For a real application, store `password_hash()` values and check them with `password_verify()`.
