import os
import sqlite3
from dotenv import load_dotenv

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(__file__), "traffic.db")

def get_db_connection():
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row # To return dict-like objects
        return conn
    except Exception as e:
        print(f"SQLite connection failed: {e}")
        return None

def init_db():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS traffic_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location TEXT,
                latitude REAL,
                longitude REAL,
                vehicle_count INTEGER,
                density TEXT,
                congestion_level TEXT,
                anomaly TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()
        print("SQLite Database initialized successfully.")

def insert_traffic_log(fused_data):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO traffic_logs (location, latitude, longitude, vehicle_count, density, congestion_level, anomaly)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                fused_data.get("location", ""),
                fused_data.get("latitude", 0.0),
                fused_data.get("longitude", 0.0),
                fused_data.get("vehicle_count", 0),
                fused_data.get("density", ""),
                fused_data.get("congestion_level", ""),
                fused_data.get("anomaly", "None")
            ))
            conn.commit()
        except Exception as e:
            print(f"Error inserting traffic log: {e}")
        finally:
            conn.close()

def get_recent_traffic_logs(limit=10):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM traffic_logs
                ORDER BY timestamp DESC
                LIMIT ?
            """, (limit,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error fetching traffic logs: {e}")
            return []
        finally:
            conn.close()
    return []
