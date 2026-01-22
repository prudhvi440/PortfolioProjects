from __future__ import annotations

import sqlite3

DB_NAME = "farm_data.db"


def main() -> None:
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            count INTEGER NOT NULL,
            zone TEXT NOT NULL,
            synced_status INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    conn.commit()
    conn.close()
    print(f"Initialized {DB_NAME} with detections table.")


if __name__ == "__main__":
    main()
