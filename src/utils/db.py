import sqlite3
import os

def get_connection(db_path="output/asana_simulation.sqlite"):
    """Creates a connection to the SQLite database."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path="output/asana_simulation.sqlite", schema_path="schema.sql"):
    """Initializes the database with the schema."""
    conn = get_connection(db_path)
    with open(schema_path, "r") as f:
        schema = f.read()
    conn.executescript(schema)
    conn.commit()
    conn.close()
