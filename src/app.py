"""
High School Management System API

A super simple FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from pathlib import Path
import sqlite3
import os
from typing import Dict, Any, List

app = FastAPI(title="Mergington High School API",
              description="API for viewing and signing up for extracurricular activities")

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=current_dir / "static"), name="static")

# SQLite database path (persisted in the project root). Can be overridden
# by setting the MHS_DB_PATH environment variable (used in tests).
DB_PATH = Path(os.environ.get("MHS_DB_PATH", str(current_dir.parent / "data.db")))

# Initial seed data (migrated from previous in-memory representation)
INITIAL_ACTIVITIES = {
    "Chess Club": {
        "description": "Learn strategies and compete in chess tournaments",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 12,
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
    },
    "Programming Class": {
        "description": "Learn programming fundamentals and build software projects",
        "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
        "max_participants": 20,
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
    },
    "Gym Class": {
        "description": "Physical education and sports activities",
        "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
        "max_participants": 30,
        "participants": ["john@mergington.edu", "olivia@mergington.edu"]
    },
    "Soccer Team": {
        "description": "Join the school soccer team and compete in matches",
        "schedule": "Tuesdays and Thursdays, 4:00 PM - 5:30 PM",
        "max_participants": 22,
        "participants": ["liam@mergington.edu", "noah@mergington.edu"]
    },
    "Basketball Team": {
        "description": "Practice and play basketball with the school team",
        "schedule": "Wednesdays and Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 15,
        "participants": ["ava@mergington.edu", "mia@mergington.edu"]
    },
    "Art Club": {
        "description": "Explore your creativity through painting and drawing",
        "schedule": "Thursdays, 3:30 PM - 5:00 PM",
        "max_participants": 15,
        "participants": ["amelia@mergington.edu", "harper@mergington.edu"]
    },
    "Drama Club": {
        "description": "Act, direct, and produce plays and performances",
        "schedule": "Mondays and Wednesdays, 4:00 PM - 5:30 PM",
        "max_participants": 20,
        "participants": ["ella@mergington.edu", "scarlett@mergington.edu"]
    },
    "Math Club": {
        "description": "Solve challenging problems and participate in math competitions",
        "schedule": "Tuesdays, 3:30 PM - 4:30 PM",
        "max_participants": 10,
        "participants": ["james@mergington.edu", "benjamin@mergington.edu"]
    },
    "Debate Team": {
        "description": "Develop public speaking and argumentation skills",
        "schedule": "Fridays, 4:00 PM - 5:30 PM",
        "max_participants": 12,
        "participants": ["charlotte@mergington.edu", "henry@mergington.edu"]
    }
}


def get_connection():
    """Return a new sqlite3 connection (use per-request)."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables and seed initial data if needed."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = get_connection()
    cur = conn.cursor()

    # Create tables
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT,
            schedule TEXT,
            max_participants INTEGER
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS participants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            activity_id INTEGER NOT NULL,
            email TEXT NOT NULL,
            UNIQUE(activity_id, email),
            FOREIGN KEY(activity_id) REFERENCES activities(id) ON DELETE CASCADE
        )
        """
    )

    # Seed activities if table is empty
    cur.execute("SELECT COUNT(1) as cnt FROM activities")
    row = cur.fetchone()
    if row and row["cnt"] == 0:
        for name, data in INITIAL_ACTIVITIES.items():
            cur.execute(
                "INSERT INTO activities (name, description, schedule, max_participants) VALUES (?, ?, ?, ?)",
                (name, data.get("description"), data.get("schedule"), data.get("max_participants"))
            )
            activity_id = cur.lastrowid
            for email in data.get("participants", []):
                cur.execute(
                    "INSERT OR IGNORE INTO participants (activity_id, email) VALUES (?, ?)",
                    (activity_id, email)
                )

    conn.commit()
    conn.close()


def fetch_activities() -> Dict[str, Any]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM activities ORDER BY name")
    activities = {}
    for row in cur.fetchall():
        activity_id = row["id"]
        cur.execute("SELECT email FROM participants WHERE activity_id = ? ORDER BY email", (activity_id,))
        participants = [r["email"] for r in cur.fetchall()]
        activities[row["name"]] = {
            "description": row["description"],
            "schedule": row["schedule"],
            "max_participants": row["max_participants"],
            "participants": participants,
        }

    conn.close()
    return activities


def find_activity_by_name(conn: sqlite3.Connection, name: str):
    cur = conn.cursor()
    cur.execute("SELECT * FROM activities WHERE name = ?", (name,))
    return cur.fetchone()


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities():
    return fetch_activities()


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str):
    """Sign up a student for an activity (persists to SQLite)."""
    conn = get_connection()
    try:
        activity = find_activity_by_name(conn, activity_name)
        if not activity:
            raise HTTPException(status_code=404, detail="Activity not found")

        activity_id = activity["id"]
        # Check if already signed up
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM participants WHERE activity_id = ? AND email = ?", (activity_id, email))
        if cur.fetchone():
            raise HTTPException(status_code=400, detail="Student is already signed up")

        # Check capacity
        cur.execute("SELECT COUNT(1) as cnt FROM participants WHERE activity_id = ?", (activity_id,))
        cnt = cur.fetchone()["cnt"]
        max_p = activity["max_participants"] if activity["max_participants"] is not None else 0
        if max_p and cnt >= max_p:
            raise HTTPException(status_code=400, detail="Activity is full")

        cur.execute("INSERT INTO participants (activity_id, email) VALUES (?, ?)", (activity_id, email))
        conn.commit()
        return {"message": f"Signed up {email} for {activity_name}"}
    finally:
        conn.close()


@app.delete("/activities/{activity_name}/unregister")
def unregister_from_activity(activity_name: str, email: str):
    """Unregister a student from an activity (persists to SQLite)."""
    conn = get_connection()
    try:
        activity = find_activity_by_name(conn, activity_name)
        if not activity:
            raise HTTPException(status_code=404, detail="Activity not found")

        activity_id = activity["id"]
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM participants WHERE activity_id = ? AND email = ?", (activity_id, email))
        if not cur.fetchone():
            raise HTTPException(status_code=400, detail="Student is not signed up for this activity")

        cur.execute("DELETE FROM participants WHERE activity_id = ? AND email = ?", (activity_id, email))
        conn.commit()
        return {"message": f"Unregistered {email} from {activity_name}"}
    finally:
        conn.close()

