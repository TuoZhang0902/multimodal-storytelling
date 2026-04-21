import os
import json
import sqlite3
import time
from typing import Any, Dict, Optional

DEFAULT_DB_PATH = "/home/jupyter/cocobunai_micro/image_data/runs.db"

SCHEMA_SQL = """
PRAGMA journal_mode=WAL;
PRAGMA synchronous=NORMAL;

CREATE TABLE IF NOT EXISTS runs (
  run_id TEXT PRIMARY KEY,
  created_at REAL NOT NULL,
  status TEXT NOT NULL,
  params_json TEXT
);

CREATE TABLE IF NOT EXISTS images (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id TEXT NOT NULL,
  created_at REAL NOT NULL,
  frame INTEGER,
  style TEXT,
  uri TEXT,
  seed INTEGER,
  error TEXT,
  meta_json TEXT
);

CREATE INDEX IF NOT EXISTS idx_images_run_id ON images(run_id);
"""

class RunStore:
    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        self.db_path = db_path
        parent = os.path.dirname(db_path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=30)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(SCHEMA_SQL)
            conn.commit()

    def create_run(self, run_id: str, params: Dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO runs (run_id, created_at, status, params_json) VALUES (?, ?, ?, ?)",
                (run_id, time.time(), "RUNNING", json.dumps(params)),
            )
            conn.commit()

    def update_status(self, run_id: str, status: str) -> None:
        with self._connect() as conn:
            conn.execute("UPDATE runs SET status=? WHERE run_id=?", (status, run_id))
            conn.commit()

    def add_image_record(
        self,
        run_id: str,
        frame: Optional[int],
        style: str,
        uri: Optional[str],
        seed: Optional[int] = None,
        error: Optional[str] = None,
        meta: Optional[Dict[str, Any]] = None,
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO images (run_id, created_at, frame, style, uri, seed, error, meta_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    time.time(),
                    frame,
                    style,
                    uri,
                    seed,
                    error,
                    json.dumps(meta or {}),
                ),
            )
            conn.commit()

    def get_run(self, run_id: str) -> Dict[str, Any]:
        with self._connect() as conn:
            r = conn.execute("SELECT * FROM runs WHERE run_id=?", (run_id,)).fetchone()
            if not r:
                raise KeyError(run_id)
            imgs = conn.execute(
                "SELECT * FROM images WHERE run_id=? ORDER BY id ASC", (run_id,)
            ).fetchall()
            return {
                "run": dict(r),
                "images": [dict(x) for x in imgs],
            }