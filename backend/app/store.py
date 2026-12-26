import json
import os
import sqlite3
from pathlib import Path
from threading import Lock
from .models import ImportJob


class JobStore:
    """Small SQLite store. Its directory must be writable by the CARDX service user."""

    def __init__(self, database_path: str | None = None):
        self.database_path = database_path or os.getenv("CARDX_DATABASE_PATH", "./cardx.db")
        Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = Lock()
        with self._connect() as connection:
            connection.execute("CREATE TABLE IF NOT EXISTS import_jobs (job_id TEXT PRIMARY KEY, payload TEXT NOT NULL)")

    def _connect(self):
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    def save(self, job: ImportJob) -> ImportJob:
        payload = job.model_dump(mode="json")
        with self._lock, self._connect() as connection:
            connection.execute("INSERT INTO import_jobs(job_id, payload) VALUES(?, ?) ON CONFLICT(job_id) DO UPDATE SET payload=excluded.payload", (job.job_id, json.dumps(payload)))
        return job

    def get(self, job_id: str) -> ImportJob | None:
        with self._lock, self._connect() as connection:
            row = connection.execute("SELECT payload FROM import_jobs WHERE job_id = ?", (job_id,)).fetchone()
        return ImportJob.model_validate_json(row["payload"]) if row else None

    def list(self) -> list[ImportJob]:
        with self._lock, self._connect() as connection:
            rows = connection.execute("SELECT payload FROM import_jobs ORDER BY rowid DESC").fetchall()
        return [ImportJob.model_validate_json(row["payload"]) for row in rows]
