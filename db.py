import sqlite3
from contextlib import contextmanager

DB_PATH = "family.db"


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                due_date TEXT,
                assignee TEXT,
                created_by TEXT,
                done INTEGER DEFAULT 0,
                reminded INTEGER DEFAULT 0
            )
        """)
        conn.commit()


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def add_task(title: str, due_date: str | None, assignee: str | None, created_by: str) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO tasks (title, due_date, assignee, created_by) VALUES (?, ?, ?, ?)",
            (title, due_date, assignee, created_by),
        )
        conn.commit()
        return cur.lastrowid


def list_tasks(include_done: bool = False):
    with get_conn() as conn:
        query = "SELECT * FROM tasks"
        if not include_done:
            query += " WHERE done = 0"
        query += " ORDER BY (due_date IS NULL), due_date"
        return conn.execute(query).fetchall()


def mark_done(task_id: int) -> bool:
    with get_conn() as conn:
        cur = conn.execute("UPDATE tasks SET done = 1 WHERE id = ?", (task_id,))
        conn.commit()
        return cur.rowcount > 0


def delete_task(task_id: int) -> bool:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        return cur.rowcount > 0


def tasks_due_unreminded(date_str: str):
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM tasks WHERE due_date = ? AND done = 0 AND reminded = 0",
            (date_str,),
        ).fetchall()


def mark_reminded(task_id: int):
    with get_conn() as conn:
        conn.execute("UPDATE tasks SET reminded = 1 WHERE id = ?", (task_id,))
        conn.commit()
