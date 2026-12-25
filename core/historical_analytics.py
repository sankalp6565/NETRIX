
import sqlite3
import threading
import os
from datetime import datetime


class HistoricalAnalytics:

    def __init__(self, db_path="database/traffic_history.db"):

        os.makedirs(os.path.dirname(db_path), exist_ok=True)

        self.db_path = db_path
        self.lock = threading.RLock()

        self.connection = sqlite3.connect(
    self.db_path,
    check_same_thread=False
)

        self.create_tables()

    def create_tables(self):

        cursor = self.connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS traffic_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                packets_per_second REAL,
                bytes_per_second REAL,
                total_packets INTEGER,
                total_bytes INTEGER
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_traffic_timestamp
            ON traffic_history(timestamp)
        """)

        self.connection.commit()

    def record_sample(
        self,
        pps,
        bps,
        total_packets,
        total_bytes
    ):
        with self.lock:

            timestamp = datetime.now().isoformat()

            cursor = self.connection.cursor()

            cursor.execute("""
                INSERT INTO traffic_history (
                    timestamp,
                    packets_per_second,
                    bytes_per_second,
                    total_packets,
                    total_bytes
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                timestamp,
                pps,
                bps,
                total_packets,
                total_bytes
            ))

            self.connection.commit()

    def get_recent_samples(self, limit=100):
        with self.lock:

            cursor = self.connection.cursor()

            cursor.execute("""
                SELECT *
                FROM traffic_history
                ORDER BY id DESC
                LIMIT ?
            """, (limit,))

            return cursor.fetchall()

    def close(self):
        with self.lock:

            self.connection.close()
