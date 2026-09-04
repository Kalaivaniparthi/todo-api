# Task API

A simple To-Do List CRUD API built with FastAPI and SQLite.

---

## Features

- ✅ Full CRUD operations (Create, Read, Update, Delete)
- ✅ SQLite database (data survives restarts!)
- ✅ Input validation
- ✅ Swagger UI documentation
- ✅ Proper HTTP status codes (200, 201, 204, 400, 404)
- ✅ In-memory storage replaced with persistent database

---

## Tech Stack

| Component | Technology |
| :--- | :--- |
| Language | Python 3.10+ |
| Framework | FastAPI |
| Database | SQLite 3 |
| Server | Uvicorn |

---

## Why SQLite?

SQLite was chosen for this project because:

- **Lightweight** – No separate server installation required
- **Built-in** – Comes with Python, no extra dependencies
- **File-based** – Everything stored in a single `.db` file
- **Perfect for learning** – Great way to understand database fundamentals
- **Data persistence** – Data survives server restarts

---

## Database

| Property | Value |
| :--- | :--- |
| **File** | `tasks.db` |
| **Table** | `tasks` |
| **Location** | Root of the project folder |

### Table Schema

```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    done INTEGER NOT NULL DEFAULT 0
);

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install fastapi uvicorn
