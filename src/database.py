import os
import sqlite3
import time

from config import DB_PATH


def get_connection(db_path=DB_PATH):
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.execute("""CREATE TABLE IF NOT EXISTS sensor_events (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        ts TEXT NOT NULL,
                        sensor TEXT NOT NULL,
                        status TEXT,
                        temperature REAL,
                        humidity REAL)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS alerts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        ts TEXT NOT NULL,
                        level TEXT NOT NULL,
                        source TEXT,
                        message TEXT)""")
    conn.commit()
    return conn


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def add_sensor_event(conn, sensor, status, temperature=None, humidity=None):
    conn.execute("INSERT INTO sensor_events (ts, sensor, status, temperature, humidity) VALUES (?, ?, ?, ?, ?)",
                 (now(), sensor, status, temperature, humidity))
    conn.commit()


def add_alert(conn, level, source, message):
    conn.execute("INSERT INTO alerts (ts, level, source, message) VALUES (?, ?, ?, ?)",
                 (now(), level, source, message))
    conn.commit()


def last_alerts(conn, limit=10):
    return conn.execute("SELECT ts, level, source, message FROM alerts ORDER BY id DESC LIMIT ?", (limit,)).fetchall()


def last_sensor_events(conn, limit=10):
    return conn.execute("SELECT ts, sensor, status, temperature, humidity FROM sensor_events ORDER BY id DESC LIMIT ?",
                        (limit,)).fetchall()
