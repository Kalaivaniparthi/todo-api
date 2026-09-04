from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import sqlite3
import os

# ============================================
# 1. CREATE THE APP
# ============================================
app = FastAPI(
    title="Task API",
    description="A simple To-Do List CRUD API with SQLite",
    version="1.0.0"
)

# ============================================
# 2. DATABASE SETUP
# ============================================

DB_NAME = "tasks.db"

def get_db_connection():
    """Create a connection to the SQLite database"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # This lets us access columns by name
    return conn

def init_database():
    """Create the tasks table if it doesn't exist, and insert example tasks if empty"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create the table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0
        )
    ''')
    
    # Check if the table is empty
    cursor.execute("SELECT COUNT(*) FROM tasks")
    count = cursor.fetchone()[0]
    
    # Insert example tasks only if the table is empty
    if count == 0:
        example_tasks = [
            ("Learn FastAPI", 0),
            ("Build a CRUD API", 0),
            ("Deploy to GitHub", 1)
        ]
        cursor.executemany(
            "INSERT INTO tasks (title, done) VALUES (?, ?)",
            example_tasks
        )
        conn.commit()
        print("✅ Example tasks inserted successfully!")
    
    conn.close()
    print("✅ Database initialized successfully!")

# Initialize the database when the app starts
init_database()

# ============================================
# 3. DATA MODELS (for validation)
# ============================================
class TaskCreate(BaseModel):
    title: str

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None

# ============================================
# 4. HELPER FUNCTIONS
# ============================================
def find_task(task_id: int):
    """Find a task by ID using SQL"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    task = cursor.fetchone()
    conn.close()
    return task

# ============================================
# 5. ENDPOINTS
# ============================================

# GET / - API information
@app.get("/", summary="API info")
def root():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"],
        "database": "SQLite"
    }

# GET /health - Health check
@app.get("/health", summary="Health check")
def health():
    return {"status": "ok"}

# GET /tasks - List all tasks
@app.get("/tasks", summary="List all tasks")
def get_tasks():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks")
    tasks = cursor.fetchall()
    conn.close()
    # Convert sqlite3.Row objects to dictionaries
    return [dict(task) for task in tasks]

# GET /tasks/{task_id} - Get one task
@app.get("/tasks/{task_id}", summary="Get one task")
def get_task(task_id: int):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return dict(task)

# POST /tasks - Create a new task
@app.post("/tasks", status_code=201, summary="Create a new task")
def create_task(task_data: TaskCreate):
    # Validate input
    if not task_data.title or task_data.title.strip() == "":
        raise HTTPException(status_code=400, detail="Title is required and cannot be empty")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, done) VALUES (?, ?)",
        (task_data.title.strip(), 0)
    )
    conn.commit()
    
    # Get the newly created task
    task_id = cursor.lastrowid
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    new_task = cursor.fetchone()
    conn.close()
    
    return dict(new_task)

# PUT /tasks/{task_id} - Update a task
@app.put("/tasks/{task_id}", summary="Update a task")
def update_task(task_id: int, task_data: TaskUpdate):
    # Check if task exists
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    # Build the update query dynamically
    updates = []
    values = []
    
    if task_data.title is not None:
        if not task_data.title or task_data.title.strip() == "":
            raise HTTPException(status_code=400, detail="Title cannot be empty")
        updates.append("title = ?")
        values.append(task_data.title.strip())
    
    if task_data.done is not None:
        updates.append("done = ?")
        values.append(1 if task_data.done else 0)
    
    if not updates:
        # Nothing to update
        return dict(task)
    
    # Execute update
    values.append(task_id)
    query = f"UPDATE tasks SET {', '.join(updates)} WHERE id = ?"
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(query, values)
    conn.commit()
    conn.close()
    
    # Return the updated task
    updated_task = find_task(task_id)
    return dict(updated_task)

# DELETE /tasks/{task_id} - Delete a task
@app.delete("/tasks/{task_id}", status_code=204, summary="Delete a task")
def delete_task(task_id: int):
    # Check if task exists
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    
    return None
    