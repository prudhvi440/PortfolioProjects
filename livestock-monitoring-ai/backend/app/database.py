from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

DB_PATH = Path(__file__).with_name("farmvision.db")


@dataclass
class AlertRow:
    id: str
    livestock_id: str | None
    alert_type: str
    severity: str
    message: str
    status: str
    created_at: str


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS livestock_vitals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            livestock_id TEXT NOT NULL,
            recorded_at TEXT NOT NULL,
            heart_rate_bpm INTEGER,
            temperature_c REAL,
            latitude REAL,
            longitude REAL,
            source TEXT,
            metadata TEXT
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS alerts (
            id TEXT PRIMARY KEY,
            livestock_id TEXT,
            alert_type TEXT NOT NULL,
            severity TEXT NOT NULL,
            message TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'open',
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def insert_vitals(
    livestock_id: str,
    recorded_at: str,
    heart_rate_bpm: int | None,
    temperature_c: float | None,
    latitude: float | None,
    longitude: float | None,
    source: str | None,
    metadata: dict | None,
) -> None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO livestock_vitals (
            livestock_id,
            recorded_at,
            heart_rate_bpm,
            temperature_c,
            latitude,
            longitude,
            source,
            metadata
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            livestock_id,
            recorded_at,
            heart_rate_bpm,
            temperature_c,
            latitude,
            longitude,
            source,
            json.dumps(metadata) if metadata else None,
        ),
    )
    conn.commit()
    conn.close()


def fetch_alerts(
    livestock_id: str | None,
    status: str | None,
) -> Iterable[AlertRow]:
    conn = get_connection()
    cursor = conn.cursor()
    query = (
        "SELECT id, livestock_id, alert_type, severity, message, status, created_at "
        "FROM alerts"
    )
    filters = []
    params: list[str] = []
    if livestock_id:
        filters.append("livestock_id = ?")
        params.append(livestock_id)
    if status:
        filters.append("status = ?")
        params.append(status)
    if filters:
        query += " WHERE " + " AND ".join(filters)
    cursor.execute(query, params)
    rows = [
        AlertRow(
            id=row["id"],
            livestock_id=row["livestock_id"],
            alert_type=row["alert_type"],
            severity=row["severity"],
            message=row["message"],
            status=row["status"],
            created_at=row["created_at"],
        )
        for row in cursor.fetchall()
    ]
    conn.close()
    return rows
