import sqlite3
import os
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple
from contextlib import contextmanager
from config import DB_PATH, DATA_DIR
from utils.encryption import EncryptionUtil


class Database:
    _instance = None
    _connection = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self._connect()
        self._create_tables()
        self._encryption = EncryptionUtil()

    def _connect(self):
        try:
            self._connection = sqlite3.connect(str(DB_PATH))
            self._connection.row_factory = sqlite3.Row
            self._connection.execute("PRAGMA foreign_keys = ON")
        except sqlite3.Error as e:
            raise Exception(f"数据库连接失败: {e}")

    @contextmanager
    def get_cursor(self):
        if self._connection is None:
            self._connect()
        cursor = self._connection.cursor()
        try:
            yield cursor
            self._connection.commit()
        except Exception as e:
            self._connection.rollback()
            raise e
        finally:
            cursor.close()

    def _create_tables(self):
        tables_sql = [
            """
            CREATE TABLE IF NOT EXISTS family_members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                relation TEXT NOT NULL,
                gender TEXT,
                birth_date TEXT,
                phone TEXT,
                id_card TEXT,
                blood_type TEXT,
                height REAL,
                weight REAL,
                allergies TEXT,
                chronic_diseases TEXT,
                notes TEXT,
                avatar BLOB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS medical_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                member_id INTEGER NOT NULL,
                report_type TEXT NOT NULL,
                report_date TEXT NOT NULL,
                hospital TEXT,
                department TEXT,
                doctor TEXT,
                diagnosis TEXT,
                conclusion TEXT,
                file_path TEXT,
                file_data BLOB,
                is_ocr_processed INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (member_id) REFERENCES family_members(id) ON DELETE CASCADE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS health_indicators (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_id INTEGER,
                member_id INTEGER NOT NULL,
                indicator_category TEXT NOT NULL,
                indicator_code TEXT NOT NULL,
                indicator_name TEXT NOT NULL,
                value TEXT NOT NULL,
                unit TEXT,
                reference_range TEXT,
                is_abnormal INTEGER DEFAULT 0,
                measure_date TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (report_id) REFERENCES medical_reports(id) ON DELETE CASCADE,
                FOREIGN KEY (member_id) REFERENCES family_members(id) ON DELETE CASCADE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS medication_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                member_id INTEGER NOT NULL,
                drug_name TEXT NOT NULL,
                dosage TEXT,
                frequency TEXT,
                start_date TEXT,
                end_date TEXT,
                notes TEXT,
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (member_id) REFERENCES family_members(id) ON DELETE CASCADE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                member_id INTEGER,
                reminder_type TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                reminder_time TEXT NOT NULL,
                repeat_interval TEXT,
                is_enabled INTEGER DEFAULT 1,
                is_completed INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (member_id) REFERENCES family_members(id) ON DELETE SET NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS visit_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                member_id INTEGER NOT NULL,
                visit_date TEXT NOT NULL,
                hospital TEXT,
                department TEXT,
                doctor TEXT,
                symptoms TEXT,
                diagnosis TEXT,
                prescription TEXT,
                next_visit_date TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (member_id) REFERENCES family_members(id) ON DELETE CASCADE
            )
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_health_indicators_member 
            ON health_indicators(member_id)
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_health_indicators_date 
            ON health_indicators(measure_date)
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_reports_member 
            ON medical_reports(member_id)
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_reminders_time 
            ON reminders(reminder_time)
            """,
        ]

        with self.get_cursor() as cursor:
            for sql in tables_sql:
                cursor.execute(sql)

    def execute_query(self, sql: str, params: Tuple = ()) -> int:
        with self.get_cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.lastrowid

    def execute_select(self, sql: str, params: Tuple = ()) -> List[Dict[str, Any]]:
        with self.get_cursor() as cursor:
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def execute_select_one(self, sql: str, params: Tuple = ()) -> Optional[Dict[str, Any]]:
        with self.get_cursor() as cursor:
            cursor.execute(sql, params)
            row = cursor.fetchone()
            return dict(row) if row else None

    def close(self):
        if self._connection:
            self._connection.close()
            self._connection = None

    def __del__(self):
        self.close()
