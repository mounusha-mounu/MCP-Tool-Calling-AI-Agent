"""SQLite setup and connection helpers for the demo dataset."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "company.db"

DEMO_EMPLOYEES = [
    (101, "Aarav Sharma", "Data Science", "Data Scientist", 850000),
    (102, "Diya Reddy", "Data Science", "ML Engineer", 920000),
    (103, "Kabir Nair", "Engineering", "Python Developer", 780000),
    (104, "Ananya Iyer", "Engineering", "Backend Developer", 820000),
    (105, "Ishaan Patel", "Human Resources", "HR Analyst", 540000),
    (106, "Meera Rao", "Finance", "Financial Analyst", 690000),
    (107, "Vivaan Gupta", "Data Science", "Data Analyst", 650000),
    (108, "Saanvi Kumar", "Engineering", "QA Engineer", 610000),
]


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                employee_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                role TEXT NOT NULL,
                salary INTEGER NOT NULL CHECK (salary >= 0)
            )
        """)
        conn.executemany(
            "INSERT OR IGNORE INTO employees (employee_id, name, department, role, salary) VALUES (?, ?, ?, ?, ?)",
            DEMO_EMPLOYEES,
        )


if __name__ == "__main__":
    initialize_database()
    print(f"Demo database ready: {DB_PATH}")
