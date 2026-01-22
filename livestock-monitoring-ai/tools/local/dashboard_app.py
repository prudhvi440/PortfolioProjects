from __future__ import annotations

import sqlite3
from pathlib import Path

from flask import Flask

DB_NAME = "farm_data.db"
APP = Flask(__name__)


def get_latest_detection() -> tuple[str, int, str]:
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT timestamp, count, zone FROM detections ORDER BY id DESC LIMIT 1"
    )
    row = cursor.fetchone()
    conn.close()
    if row is None:
        return ("No data", 0, "unknown")
    return (row[0], row[1], row[2])


@APP.route("/")
def dashboard() -> str:
    timestamp, count, zone = get_latest_detection()
    status = "Online" if timestamp != "No data" else "Waiting for data"
    snapshot_path = Path("snapshot.jpg")
    snapshot_html = (
        f"<img src='/{snapshot_path.name}' style='max-width:100%;' />"
        if snapshot_path.exists()
        else "<p>No snapshot yet.</p>"
    )
    return f"""
    <html>
      <head>
        <meta http-equiv="refresh" content="5" />
        <title>SmartFarm LAN Dashboard</title>
      </head>
      <body style="font-family: Arial; background:#0f172a; color:#e2e8f0;">
        <h1>SmartFarm LAN Dashboard</h1>
        <p><strong>System Status:</strong> {status}</p>
        <p><strong>Latest Count:</strong> {count} in {zone}</p>
        <p><strong>Timestamp:</strong> {timestamp}</p>
        <h2>Latest Snapshot</h2>
        {snapshot_html}
      </body>
    </html>
    """


if __name__ == "__main__":
    APP.run(host="0.0.0.0", port=80)
