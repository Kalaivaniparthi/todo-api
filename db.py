# db.py
# PostgreSQL Repository - handles all database operations

import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    """Create a new database connection"""
    return psycopg2.connect(DATABASE_URL)


def init_db():
    """Ensure the table exists (idempotent - safe to run multiple times)"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id SERIAL PRIMARY KEY,
            title TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0
        )
    ''')
    conn.commit()
    cur.close()
    conn.close()


def get_all_tasks():
    """Return every task"""
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM tasks ORDER BY id")
    tasks = cur.fetchall()
    cur.close()
    conn.close()
    return tasks


def get_task(task_id: int):
    """Return one task or None"""
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
    task = cur.fetchone()
    cur.close()
    conn.close()
    return task


def create_task(title: str):
    """Insert a new task and return it"""
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute(
        "INSERT INTO tasks (title, done) VALUES (%s, %s) RETURNING *",
        (title, 0)
    )
    new_task = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return new_task


def update_task(task_id: int, title=None, done=None):
    """Update a task's fields (only provided fields are changed)"""
    updates = []
    values = []

    if title is not None:
        updates.append("title = %s")
        values.append(title)

    if done is not None:
        updates.append("done = %s")
        values.append(1 if done else 0)

    if not updates:
        return get_task(task_id)

    values.append(task_id)
    query = f"UPDATE tasks SET {', '.join(updates)} WHERE id = %s"

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(query, values)
    conn.commit()
    cur.close()
    conn.close()
    return get_task(task_id)


def delete_task(task_id: int):
    """Delete a task. Returns True if deleted, False if not found"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    deleted = cur.rowcount > 0
    conn.commit()
    cur.close()
    conn.close()
    return deleted

