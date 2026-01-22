from __future__ import annotations

import argparse
import json
import sqlite3
import time
from dataclasses import asdict, dataclass
from typing import List

import requests

DB_NAME = "farm_data.db"


@dataclass
class DetectionRow:
    id: int
    timestamp: str
    count: int
    zone: str
    synced_status: int


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Batch upload unsynced detections")
    parser.add_argument("--api", required=True, help="Cloud API endpoint")
    parser.add_argument("--interval", type=int, default=900)
    parser.add_argument("--rssi", type=int, default=-75, help="Current RSSI dBm")
    parser.add_argument("--min-rssi", type=int, default=-85)
    return parser.parse_args()


def load_unsynced(conn: sqlite3.Connection) -> List[DetectionRow]:
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, timestamp, count, zone, synced_status "
        "FROM detections WHERE synced_status = 0"
    )
    return [DetectionRow(*row) for row in cursor.fetchall()]


def mark_synced(conn: sqlite3.Connection, ids: List[int]) -> None:
    if not ids:
        return
    cursor = conn.cursor()
    cursor.execute(
        f"UPDATE detections SET synced_status = 1 WHERE id IN ({','.join('?' * len(ids))})",
        ids,
    )
    conn.commit()


def main() -> None:
    args = parse_args()
    while True:
        if args.rssi <= args.min_rssi:
            print("Skipping upload due to weak signal.")
            time.sleep(args.interval)
            continue

        conn = sqlite3.connect(DB_NAME)
        rows = load_unsynced(conn)
        if not rows:
            conn.close()
            time.sleep(args.interval)
            continue

        payload = {"detections": [asdict(row) for row in rows]}
        response = requests.post(args.api, json=payload, timeout=10)
        if response.ok:
            mark_synced(conn, [row.id for row in rows])
            print(f"Uploaded {len(rows)} rows.")
        else:
            print(f"Upload failed: {response.status_code}")
        conn.close()
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
