# TECHNO Library

The project has a static HTML/CSS/JavaScript frontend and a Django REST-style
backend. The backend uses PostgreSQL, Django sessions, and JSON endpoints.

## Requirements

- Python with Django installed
- PostgreSQL with a database named `techno_library`
- A PostgreSQL driver supported by the installed Django version

The database connection is configured in `backend/config/settings.py`. Set the
connection details for your local PostgreSQL instance there before starting the
server. Do not commit real database passwords.

## Start the backend

From the `backend` directory, apply migrations and start Django:

```powershell
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

The API is available under `http://127.0.0.1:8000/api/`. Useful endpoints
include:

- `GET /api/books/` — list books, inventory, and review summaries
- `GET|POST /api/books/<book-id>/reviews/` — read or submit a student review
- `GET /api/books/stats/` — library dashboard totals
- `POST /api/login/`, `POST /api/logout/`, and `GET /api/me/` — session access
- `POST /api/transactions/issue/` — borrow a book
- `GET /api/transactions/my-books/` — the signed-in user's borrowing history
- `GET /api/transactions/notifications/` — overdue and upcoming due-date reminders

Book reviews accept a rating from 1 to 5 and an optional comment of up to 500
characters. A student can edit their own review; each student has one review
per book.

Borrowing reminders are shown in the student dashboard for overdue loans and
loans due within the next three days. They are calculated from active
transactions; no external email service is required.

## Serve the frontend

From the repository root, serve the static pages on an allowed local origin:

```powershell
python -m http.server 5500
```

Open `http://127.0.0.1:5500/` or `http://localhost:5500/`. Keep the hostname
consistent between the frontend URL and the backend API URL so the browser
session cookie is sent correctly.

## Tests

From the `backend` directory, run:

```powershell
python manage.py test
```
