import sqlite3
import json
import logging
from datetime import datetime

logger = logging.getLogger("AsyncWebhookHub")

DB_FILE = "webhooks.db"

def init_db():
    """Initializes the SQLite database schema for logging webhook payload events."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS webhook_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            event_type TEXT NOT NULL,
            source TEXT NOT NULL,
            payload TEXT NOT NULL,
            processed INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()
    logger.info("SQLite database schema initialized successfully.")

def log_event(event_type: str, source: str, payload: dict) -> int:
    """Logs an incoming webhook payload into the database for async processing."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    timestamp = datetime.now().isoformat()
    payload_json = json.dumps(payload)
    
    cursor.execute(
        "INSERT INTO webhook_events (timestamp, event_type, source, payload) VALUES (?, ?, ?, ?)",
        (timestamp, event_type, source, payload_json)
    )
    
    event_id = cursor.lastrowid or 0
    conn.commit()
    conn.close()
    logger.info(f"Successfully logged event ID {event_id} from source: '{source}'")
    return event_id

def get_recent_events(limit: int = 10) -> list:
    """Fetches the latest webhook events logged in the system."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, timestamp, event_type, source, payload, processed FROM webhook_events ORDER BY id DESC LIMIT ?",
        (limit,)
    )
    rows = cursor.fetchall()
    conn.close()
    
    events = []
    for r in rows:
        events.append({
            "id": r[0],
            "timestamp": r[1],
            "event_type": r[2],
            "source": r[3],
            "payload": json.loads(r[4]),
            "processed": bool(r[5])
        })
    return events
