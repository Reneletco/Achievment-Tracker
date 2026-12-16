import sqlite3
import csv
from datetime import datetime
from pathlib import Path

DB_PATH = "../app.db"
BASE_DIR = Path(__file__).resolve().parent.parent
users_path = BASE_DIR/"data"/"users.csv"
achievements_path = BASE_DIR/"data"/"achievements.csv"

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY,
            role TEXT NOT NULL,
            last_name TEXT,
            first_name TEXT,
            middle_name TEXT,
            email TEXT,
            faculty TEXT,
            department TEXT,
            direction TEXT,
            group_code TEXT,
            course INTEGER,
            admission_year INTEGER,
            gpa REAL,
            position TEXT,
            company TEXT,
            industry TEXT,
            website TEXT,
            research_interests TEXT,
            registration_date TEXT,
            is_active INTEGER
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS achievements (
            achievement_id TEXT PRIMARY KEY,
            student_id TEXT NOT NULL,
            category TEXT,
            level TEXT,
            title TEXT,
            description TEXT,
            achievement_date TEXT,
            created_at TEXT,
            status TEXT,
            reviewed_by TEXT,
            reviewed_at TEXT,
            reviewer_comment TEXT,
            points INTEGER,
            proof_file TEXT,
            FOREIGN KEY (student_id) REFERENCES users(user_id)
        )
    """)

    conn.commit()
    conn.close()


def _parse_date(value):
    if not value or not value.strip():
        return None
    return datetime.strptime(value.strip(), "%Y-%m-%d").date().isoformat()


def _to_int(value):
    return int(value) if value and value.strip() else None


def _to_float(value):
    return float(value) if value and value.strip() else None


def _to_bool(value):
    return 1 if value and value.strip().lower() == "true" else 0


def import_users(path=users_path):
    conn = get_conn()
    cur = conn.cursor()
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cur.execute("SELECT 1 FROM users WHERE user_id = ?", (row["user_id"],))
            if cur.fetchone():
                continue
            cur.execute("""
                INSERT INTO users (
                    user_id, role, last_name, first_name, middle_name, email,
                    faculty, department, direction, group_code, course,
                    admission_year, gpa, position, company, industry, website,
                    research_interests, registration_date, is_active
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                row["user_id"],
                row["role"],
                row["last_name"] or None,
                row["first_name"] or None,
                row["middle_name"] or None,
                row["email"] or None,
                row["faculty"] or None,
                row["department"] or None,
                row["direction"] or None,
                row["group_code"] or None,
                _to_int(row["course"]),
                _to_int(row["admission_year"]),
                _to_float(row["gpa"]),
                row["position"] or None,
                row["company"] or None,
                row["industry"] or None,
                row["website"] or None,
                row["research_interests"] or None,
                _parse_date(row["registration_date"]),
                _to_bool(row["is_active"]),
            ))
    conn.commit()
    conn.close()

def import_achievements(path=achievements_path):
    conn = get_conn()
    conn = get_conn()
    cur = conn.cursor()
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cur.execute(
                "SELECT 1 FROM achievements WHERE achievement_id = ?",
                (row["achievement_id"],),
            )
            if cur.fetchone():
                continue
            cur.execute("""
                INSERT INTO achievements (
                    achievement_id, student_id, category, level, title,
                    description, achievement_date, created_at, status,
                    reviewed_by, reviewed_at, reviewer_comment, points, proof_file
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                row["achievement_id"],
                row["student_id"],
                row["category"] or None,
                row["level"] or None,
                row["title"] or None,
                row["description"] or None,
                _parse_date(row["achievement_date"]),
                _parse_date(row["created_at"]),
                row["status"] or None,
                row["reviewed_by"] or None,
                _parse_date(row["reviewed_at"]),
                row["reviewer_comment"] or None,
                _to_int(row["points"]),
                row["proof_file"] or None,
            ))
    conn.commit()
    conn.close()


def import_all():
    init_db()
    import_users()
    import_achievements()

def next_achievement_id():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT achievement_id FROM achievements ORDER BY achievement_id DESC LIMIT 1")
    row = cur.fetchone()
    conn.close()
    if not row:
        return "A00001"
    last = row["achievement_id"]
    num = int(last[1:]) + 1
    return "A" + str(num).zfill(5)

def next_user_id():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT user_id FROM users ORDER BY user_id DESC LIMIT 1")
    row = cur.fetchone()
    conn.close()
    if not row:
        return "U0001"
    last = row["user_id"]
    num = int(last[1:]) + 1
    return "U" + str(num).zfill(4)