import os
import sqlite3
from datetime import datetime

STORAGE_FOLDER = "storage"
DB_PATH = os.path.join(STORAGE_FOLDER, "phishing.db")


def get_connection():
    os.makedirs(STORAGE_FOLDER, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us read columns by name
    return conn


def init_db():
    """Create the tables if they don't exist yet."""
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            email_preview TEXT NOT NULL,
            prediction TEXT NOT NULL,
            phishing_probability REAL NOT NULL,
            scanned_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)
    conn.commit()
    conn.close()


def create_user(username, password_hash):
    """Returns the new user's id. Raises an error if the username is taken."""
    conn = get_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
            (username, password_hash, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_user_by_username(username):
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
    finally:
        conn.close()


def save_scan(user_id, email_preview, prediction, probability):
    conn = get_connection()
    try:
        conn.execute(
            """INSERT INTO scans (user_id, email_preview, prediction,
                                  phishing_probability, scanned_at)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, email_preview, prediction, probability,
             datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        conn.commit()
    finally:
        conn.close()


def get_scans(user_id):
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM scans WHERE user_id = ? ORDER BY id DESC", (user_id,)
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_scan(scan_id, user_id):
    """Returns one scan only if it belongs to this user."""
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT * FROM scans WHERE id = ? AND user_id = ?",
            (scan_id, user_id),
        ).fetchone()
    finally:
        conn.close()


def get_stats(user_id):
    conn = get_connection()
    try:
        row = conn.execute(
            """SELECT COUNT(*) AS total,
                      SUM(CASE WHEN prediction = 'Phishing' THEN 1 ELSE 0 END) AS phishing,
                      SUM(CASE WHEN prediction = 'Safe' THEN 1 ELSE 0 END) AS safe
               FROM scans WHERE user_id = ?""",
            (user_id,),
        ).fetchone()
        return {
            "total": row["total"],
            "phishing": row["phishing"] or 0,
            "safe": row["safe"] or 0,
        }
    finally:
        conn.close()