from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from typing import Optional
from app import db

app = FastAPI(title="University Achievements API (SQLite)")

db.init_db()


def row_to_dict(row):
    return dict(row) if row else None

@app.get("/")
def index():
    return FileResponse("index.html")

@app.get("/users")
def get_users(
    role: Optional[str] = None,
    faculty: Optional[str] = None,
    is_active: Optional[bool] = None,
):
    conn = db.get_conn()
    cur = conn.cursor()
    sql = "SELECT * FROM users WHERE 1=1"
    params = []
    if role:
        sql += " AND role = ?"
        params.append(role)
    if faculty:
        sql += " AND faculty = ?"
        params.append(faculty)
    if is_active is not None:
        sql += " AND is_active = ?"
        params.append(1 if is_active else 0)
    cur.execute(sql, params)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


@app.get("/users/{user_id}")
def get_user(user_id: str):
    conn = db.get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="User not found")
    return dict(row)


@app.post("/users")
def create_user(user: dict):
    conn = db.get_conn()
    cur = conn.cursor()

    user_id = user.get("user_id")
    if not user_id:
        user_id = db.next_user_id()
    else:
        cur.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,))
        if cur.fetchone():
            conn.close()
            raise HTTPException(status_code=400, detail="User already exists")

    allowed = [
        "role", "last_name", "first_name", "middle_name", "email",
        "faculty", "department", "direction", "group_code", "course",
        "admission_year", "gpa", "position", "company", "industry", "website",
        "research_interests", "registration_date", "is_active",
    ]
    data = {k: user.get(k) for k in allowed}
    if data.get("is_active") is not None:
        data["is_active"] = 1 if data["is_active"] else 0

    cols = "user_id, " + ", ".join(allowed)
    placeholders = ", ".join(["?"] * (len(allowed) + 1))
    values = [user_id] + [data[k] for k in allowed]

    cur.execute(f"INSERT INTO users ({cols}) VALUES ({placeholders})", values)
    conn.commit()
    cur.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    row = dict(cur.fetchone())
    conn.close()
    return row

@app.delete("/users/{user_id}")
def delete_user(user_id: str):
    conn = db.get_conn()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="User not found")
    cur.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()
    return {"message": "User deleted"}



@app.get("/achievements")
def get_achievements(
    student_id: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    level: Optional[str] = None,
):
    conn = db.get_conn()
    cur = conn.cursor()
    sql = "SELECT * FROM achievements WHERE 1=1"
    params = []
    if student_id:
        sql += " AND student_id = ?"
        params.append(student_id)
    if category:
        sql += " AND category = ?"
        params.append(category)
    if status:
        sql += " AND status = ?"
        params.append(status)
    if level:
        sql += " AND level = ?"
        params.append(level)
    cur.execute(sql, params)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


@app.get("/achievements/{achievement_id}")
def get_achievement(achievement_id: str):
    conn = db.get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM achievements WHERE achievement_id = ?", (achievement_id,)
    )
    row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Achievement not found")
    return dict(row)


@app.post("/achievements")
def create_achievement(ach: dict):
    conn = db.get_conn()
    cur = conn.cursor()

    student_id = ach.get("student_id")
    cur.execute("SELECT 1 FROM users WHERE user_id = ?", (student_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Student not found")

    achievement_id = ach.get("achievement_id")
    if not achievement_id:
        achievement_id = db.next_achievement_id()
    else:
        cur.execute(
            "SELECT 1 FROM achievements WHERE achievement_id = ?",
            (achievement_id,),
        )
        if cur.fetchone():
            conn.close()
            raise HTTPException(status_code=400, detail="Achievement already exists")

    allowed = [
        "student_id", "category", "level", "title",
        "description", "achievement_date", "created_at", "status",
        "reviewed_by", "reviewed_at", "reviewer_comment", "points", "proof_file",
    ]
    data = {k: ach.get(k) for k in allowed}
    if not data.get("status"):
        data["status"] = "pending"

    cols = "achievement_id, " + ", ".join(allowed)
    placeholders = ", ".join(["?"] * (len(allowed) + 1))
    values = [achievement_id] + [data[k] for k in allowed]

    cur.execute(
        f"INSERT INTO achievements ({cols}) VALUES ({placeholders})",
        values,
    )
    conn.commit()
    cur.execute(
        "SELECT * FROM achievements WHERE achievement_id = ?",
        (achievement_id,),
    )
    row = dict(cur.fetchone())
    conn.close()
    return row

@app.put("/achievements/{achievement_id}/review")
def review_achievement(
    achievement_id: str,
    status: str = Query(..., pattern="^(approved|rejected|revision)$"),
    reviewed_by: str = Query(...),
    reviewer_comment: Optional[str] = None,
    points: Optional[int] = None,
):
    conn = db.get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT 1 FROM achievements WHERE achievement_id = ?", (achievement_id,)
    )
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Achievement not found")

    sql = "UPDATE achievements SET status = ?, reviewed_by = ?"
    params = [status, reviewed_by]
    if reviewer_comment is not None:
        sql += ", reviewer_comment = ?"
        params.append(reviewer_comment)
    if points is not None:
        sql += ", points = ?"
        params.append(points)
    sql += " WHERE achievement_id = ?"
    params.append(achievement_id)
    cur.execute(sql, params)
    conn.commit()

    cur.execute(
        "SELECT * FROM achievements WHERE achievement_id = ?", (achievement_id,)
    )
    row = dict(cur.fetchone())
    conn.close()
    return row


@app.delete("/achievements/{achievement_id}")
def delete_achievement(achievement_id: str):
    conn = db.get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT 1 FROM achievements WHERE achievement_id = ?", (achievement_id,)
    )
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Achievement not found")
    cur.execute(
        "DELETE FROM achievements WHERE achievement_id = ?", (achievement_id,)
    )
    conn.commit()
    conn.close()
    return {"message": "Achievement deleted"}


@app.get("/users/{user_id}/achievements")
def user_achievements(user_id: str):
    conn = db.get_conn()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="User not found")
    cur.execute(
        "SELECT * FROM achievements WHERE student_id = ?", (user_id,)
    )
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


@app.get("/users/{user_id}/points")
def user_points(user_id: str):
    conn = db.get_conn()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="User not found")
    cur.execute(
        "SELECT COUNT(*) AS cnt, COALESCE(SUM(points), 0) AS total "
        "FROM achievements WHERE student_id = ? AND status = 'approved'",
        (user_id,),
    )
    row = cur.fetchone()
    conn.close()
    return {
        "user_id": user_id,
        "approved_count": row["cnt"],
        "total_points": row["total"],
    }


@app.get("/stats/achievements")
def achievements_stats():
    conn = db.get_conn()
    cur = conn.cursor()
    cur.execute("SELECT status, COUNT(*) AS cnt FROM achievements GROUP BY status")
    counts = {r["status"]: r["cnt"] for r in cur.fetchall()}
    cur.execute("SELECT COUNT(*) AS cnt FROM achievements")
    total = cur.fetchone()["cnt"]
    conn.close()
    return {
        "total": total,
        "approved": counts.get("approved", 0),
        "pending": counts.get("pending", 0),
        "rejected": counts.get("rejected", 0),
        "revision": counts.get("revision", 0),
        "draft": counts.get("draft", 0),
    }

@app.post("/import")
def import_csv():
    db.import_all()
    return {"message": "Data imported"}