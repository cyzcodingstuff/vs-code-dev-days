import os
import tempfile
import sqlite3

from fastapi.testclient import TestClient


def setup_temp_db(tmp_path):
    db_file = tmp_path / "test_data.db"
    os.environ["MHS_DB_PATH"] = str(db_file)
    # Import the app after setting env so it initializes the right DB
    from src.app import app, init_db
    init_db()
    return app, db_file


def test_get_activities_and_signup(tmp_path):
    app, db_file = setup_temp_db(tmp_path)
    client = TestClient(app)

    # GET activities should return seeded activities
    r = client.get("/activities")
    assert r.status_code == 200
    data = r.json()
    assert "Chess Club" in data

    # Signup new user
    r = client.post("/activities/Chess Club/signup", params={"email": "testuser@example.com"})
    assert r.status_code == 200
    assert "Signed up testuser@example.com" in r.json()["message"]

    # Duplicate signup should fail
    r = client.post("/activities/Chess Club/signup", params={"email": "testuser@example.com"})
    assert r.status_code == 400

    # Unregister should succeed
    r = client.delete("/activities/Chess Club/unregister", params={"email": "testuser@example.com"})
    assert r.status_code == 200
