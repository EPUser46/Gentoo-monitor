# history: Keep track of disk usage over time

# Use SQLite python module, stores a database with snapshots
import sqlite3
# Use datetime & timezone from python datetime module
from datetime import datetime, timezone
from pathlib import Path

# Set up where I store the database file (in project dir)
DATABASE_PATH = Path(__file__).parent / "usage_history.db"

# initialize db if needed by running SQL
# must be called first before save/reading snapshots
def initialize_database():
    with sqlite3.connect(DATABASE_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS disk_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                used_bytes INTEGER NOT NULL,
                total_bytes INTEGER NOT NULL,
                free_bytes INTEGER NOT NULL
            )
        """)

# save_snapshot adds new row into database (snapshot of disk usage)
# using utc time
def save_snapshot(used, total, free):
    timestamp = datetime.now(timezone.utc).isoformat()

    # insert new row into db, SQLite generates ID automatically ("Autoincrement")
    # '?' are SQL placeholders replaced by values in the tuple
    with sqlite3.connect(DATABASE_PATH) as conn:
        conn.execute("""
            INSERT INTO disk_snapshots
                (timestamp, used_bytes, total_bytes, free_bytes)
            VALUES (?, ?, ?, ?)
        """, (timestamp, used, total, free))

def get_snapshots():
    with sqlite3.connect(DATABASE_PATH) as conn:
        # get list of snapshot tuples from oldest to newest
        cursor = conn.execute("""
            SELECT timestamp, used_bytes, total_bytes, free_bytes
            FROM disk_snapshots
            ORDER BY timestamp ASC
        """)
        # fetches all rows of query result as list of tuples
        return cursor.fetchall()