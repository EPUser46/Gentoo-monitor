# history: Keep track of disk usage over time

# Use SQLite python module, stores a database with snapshots
import sqlite3
# Use datetime & timezone from python datetime module
from datetime import datetime, timezone
from pathlib import Path
from contextlib import closing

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

        conn.execute("""
            CREATE TABLE IF NOT EXISTS directory_snapshots(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                root_path TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS directory_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                snapshot_id INTEGER NOT NULL,
                path TEXT NOT NULL,
                size_bytes INTEGER NOT NULL,
                FOREIGN KEY (snapshot_id)
                    REFERENCES directory_snapshots(id)
            )
        """)

# save_snapshot adds new row into database (snapshot of disk usage)
# using utc time
def save_snapshot(used, total, free):
    timestamp = datetime.now(timezone.utc).isoformat()

    # insert new row into db, SQLite generates ID automatically ("Autoincrement")
    # '?' are SQL placeholders replaced by values in the tuple
    with closing(sqlite3.connect(DATABASE_PATH)) as conn:
        with conn:
            conn.execute("""
                INSERT INTO disk_snapshots
                    (timestamp, used_bytes, total_bytes, free_bytes)
                VALUES (?, ?, ?, ?)
            """, (timestamp, used, total, free))

def get_snapshots():
    with closing(sqlite3.connect(DATABASE_PATH)) as conn:
        # get list of snapshot tuples from oldest to newest
        cursor = conn.execute("""
            SELECT timestamp, used_bytes, total_bytes, free_bytes
            FROM disk_snapshots
            ORDER BY timestamp ASC
        """)
        # fetches all rows of query result as list of tuples
        return cursor.fetchall()

def save_directory_snapshot(root_path: str, entries: list[dict]):
    timestamp = datetime.now(timezone.utc).isoformat()

    # closing() is a context manager which handles closing the db connection
    with closing(sqlite3.connect(DATABASE_PATH)) as conn:
        # inner contexgt manager takes care of atomicity of inserting snapshots
        with conn:
            cursor = conn.execute(
                """
                INSERT INTO directory_snapshots
                    (timestamp, root_path)
                VALUES (?, ?)
                """,
                (timestamp, root_path)
            )

            # SQLite creates ID whenever it inserts a new row into directory_snapshots db
            snapshot_id = cursor.lastrowid

            for entry in entries:
                conn.execute(
                    """
                    INSERT INTO directory_entries
                        (snapshot_id, path, size_bytes)
                    VALUES (?, ?, ?)
                    """,
                    (
                        snapshot_id,
                        entry["path"],
                        entry["size"]
                    )
                )
    return snapshot_id

def get_directory_snapshots(root_path: str):
    with closing(sqlite3.connect(DATABASE_PATH)) as conn:
        return conn.execute(
            """
            SELECT id, timestamp
            FROM directory_snapshots
            WHERE root_path = ?
            ORDER BY id DESC
            """,
            (root_path,)
        ).fetchall()

def get_directory_entries(snapshot_id: int):
    with closing(sqlite3.connect(DATABASE_PATH)) as conn:
        rows = conn.execute(
            """
            SELECT path, size_bytes
            FROM directory_entries
            WHERE snapshot_id = ?
            """,
            (snapshot_id,)
        ).fetchall()

    # dictionary is so that we can look up dir size from its path
    return dict(rows)