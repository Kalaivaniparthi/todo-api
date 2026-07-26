from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

# ============================================
# 1. CREATE THE APP
# ============================================
app = FastAPI(
    title="Task API",
    description="A simple To-Do List CRUD API",
    version="1.0.0"
)

# ============================================
# 2. IN-MEMORY "DATABASE"
# ============================================
tasks = [
    {"id": 1, "title": "Learn FastAPI", "done": False},
    {"id": 2, "title": "Build a CRUD API", "done": False},
    {"id": 3, "title": "Deploy to GitHub", "done": True}
]
next_id = 4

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
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None

# ============================================
# 5. ENDPOINTS
# ============================================

# GET / - API information
@app.get("/", summary="API info")
def root():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"]
    }

# GET /health - Health check
@app.get("/health", summary="Health check")
def health():
    return {"status": "ok"}

# GET /tasks - List all tasks
@app.get("/tasks", summary="List all tasks")
def get_tasks():
    return tasks

# GET /tasks/{task_id} - Get one task
@app.get("/tasks/{task_id}", summary="Get one task")
def get_task(task_id: int):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return task

# POST /tasks - Create a new task
@app.post("/tasks", status_code=201, summary="Create a new task")
def create_task(task_data: TaskCreate):
    global next_id
    
    # Validate input
    if not task_data.title or task_data.title.strip() == "":
        raise HTTPException(status_code=400, detail="Title is required and cannot be empty")
    
    # Create the task
    new_task = {
        "id": next_id,
        "title": task_data.title.strip(),
        "done": False
    }
    tasks.append(new_task)
    next_id += 1
    return new_task

# PUT /tasks/{task_id} - Update a task
@app.put("/tasks/{task_id}", summary="Update a task")
def update_task(task_id: int, task_data: TaskUpdate):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    if task_data.title is not None:
        if not task_data.title or task_data.title.strip() == "":
            raise HTTPException(status_code=400, detail="Title cannot be empty")
        task["title"] = task_data.title.strip()
    
    if task_data.done is not None:
        task["done"] = task_data.done
    
    return task

# DELETE /tasks/{task_id} - Delete a task
@app.delete("/tasks/{task_id}", status_code=204, summary="Delete a task")
def delete_task(task_id: int):
    global tasks
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    tasks = [t for t in tasks if t["id"] != task_id]
    return None

