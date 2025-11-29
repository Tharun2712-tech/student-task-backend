from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
from datetime import datetime

# Database setup
connection = sqlite3.connect("tasks.db", check_same_thread=False)
cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    priority TEXT,
    status TEXT DEFAULT 'Pending',
    due_date TEXT,
    notify TEXT DEFAULT 'None'
);
""")
connection.commit()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class Task(BaseModel):
    title: str
    priority: str
    due_date: str | None = None

class UpdateTask(BaseModel):
    status: str | None = None
    title: str | None = None


def check_and_update_notifications():
    today = datetime.now().strftime("%Y-%m-%d")

    cursor.execute("SELECT id, due_date, status FROM tasks")
    for task_id, due, status in cursor.fetchall():
        if due and due < today and status != "Completed":
            cursor.execute("UPDATE tasks SET notify='Alert' WHERE id=?", (task_id,))
        else:
            cursor.execute("UPDATE tasks SET notify='None' WHERE id=?", (task_id,))
    connection.commit()


@app.post("/tasks")
def add_task(task: Task):
    cursor.execute("INSERT INTO tasks (title, priority, due_date) VALUES (?, ?, ?)",
                   (task.title, task.priority, task.due_date))
    connection.commit()
    check_and_update_notifications()
    return {"message": "Task added"}


@app.get("/tasks")
def get_tasks():
    check_and_update_notifications()
    cursor.execute("SELECT * FROM tasks")
    rows = cursor.fetchall()
    return [{
        "id": r[0],
        "title": r[1],
        "priority": r[2],
        "status": r[3],
        "due_date": r[4],
        "notify": r[5]
    } for r in rows]


@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: UpdateTask):
    if task.status is not None:
        cursor.execute("UPDATE tasks SET status=? WHERE id=?", (task.status, task_id))

    if task.title is not None:
        cursor.execute("UPDATE tasks SET title=? WHERE id=?", (task.title, task_id))

    connection.commit()
    check_and_update_notifications()
    return {"message": "Task updated"}


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    cursor.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    connection.commit()
    check_and_update_notifications()
    return {"message": "Task deleted"}
