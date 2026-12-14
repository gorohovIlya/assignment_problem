import json
import sqlite3
from datetime import datetime
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent / "data"
DB_PATH = DATA_DIR / "history.db"
SOLUTIONS_DIR = DATA_DIR / "solutions"


def init_db():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    SOLUTIONS_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS solutions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                json_path TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_solution(payload):
    init_db()
    created_at = payload.get("created_at") or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    payload["created_at"] = created_at

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "INSERT INTO solutions (created_at, json_path) VALUES (?, ?)",
            (created_at, ""),
        )
        solution_id = int(cursor.lastrowid)
        json_path = SOLUTIONS_DIR / f"solution_{solution_id}.json"
        payload["id"] = solution_id
        json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        conn.execute(
            "UPDATE solutions SET json_path = ? WHERE id = ?",
            (str(json_path), solution_id),
        )
        conn.commit()
    return solution_id, str(json_path)


def list_solutions():
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT id, created_at, json_path FROM solutions ORDER BY id DESC"
        ).fetchall()
    return [dict(row) for row in rows]


def load_solution(json_path):
    path = Path(json_path)
    return json.loads(path.read_text(encoding="utf-8"))
