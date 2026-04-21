# db.py - Database Connection
# ─────────────────────────────────────────────
# CHANGE these values to match your MySQL setup
# ─────────────────────────────────────────────

import mysql.connector

def get_db():
    """Returns a new MySQL connection. Call this inside every route."""
    conn = mysql.connector.connect(
        host     = "localhost",
        user     = "root",          # ← your MySQL username
        password = "Tmb1402@", # ← your MySQL password
        database = "library_db"
    )
    return conn
