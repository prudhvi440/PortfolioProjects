from __future__ import annotations

from datetime import datetime
from typing import List
from uuid import UUID

from fastapi import FastAPI
from pydantic import BaseModel

from database import fetch_alerts, init_db, insert_vitals

app = FastAPI(title="FarmVision Sync API")


class VitalsPayload(BaseModel):
    livestock_id: UUID
    recorded_at: datetime
    heart_rate_bpm: int | None = None
    temperature_c: float | None = None
    latitude: float | None = None
    longitude: float | None = None
    source: str | None = None
    metadata: dict | None = None


class StatusResponse(BaseModel):
    status: str = "accepted"


class Alert(BaseModel):
    id: UUID
    livestock_id: UUID | None = None
    alert_type: str
    severity: str
    message: str
    status: str
    created_at: datetime


@app.post("/livestock/vitals", response_model=StatusResponse, status_code=202)
async def post_livestock_vitals(payload: VitalsPayload) -> StatusResponse:
    insert_vitals(
        livestock_id=str(payload.livestock_id),
        recorded_at=payload.recorded_at.isoformat(),
        heart_rate_bpm=payload.heart_rate_bpm,
        temperature_c=payload.temperature_c,
        latitude=payload.latitude,
        longitude=payload.longitude,
        source=payload.source,
        metadata=payload.metadata,
    )
    return StatusResponse()


@app.get("/alerts", response_model=List[Alert])
async def get_alerts(
    livestock_id: UUID | None = None, status: str | None = "open"
) -> List[Alert]:
    rows = fetch_alerts(
        livestock_id=str(livestock_id) if livestock_id else None,
        status=status,
    )
    return [
        Alert(
            id=UUID(row.id),
            livestock_id=UUID(row.livestock_id) if row.livestock_id else None,
            alert_type=row.alert_type,
            severity=row.severity,
            message=row.message,
            status=row.status,
            created_at=datetime.fromisoformat(row.created_at),
        )
        for row in rows
    ]


@app.on_event("startup")
async def startup() -> None:
    init_db()
