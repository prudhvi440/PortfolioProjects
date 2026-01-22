# FarmVision India (MVP)

A **production-minded, minimal** computer-vision pipeline for goat + chicken farms in
India. This MVP focuses on **proxy signals** for health risk (low activity, reduced
feeding, abnormal clustering, prolonged lying) rather than direct disease diagnosis.

> ⚠️ **Limitation**: Disease detection from raw pixels is unreliable. This system uses
> **proxy signals** that correlate with illness (reduced activity, reduced feeding,
> abnormal clustering, prolonged lying). Use it as **early warning**, not diagnosis.

## 1) Architecture + File Tree + Why (Short)

**Why this shape?** Low-light, dusty, occluded CCTV feeds benefit from a **single-pass
YOLO detector** + **lightweight tracking** + **simple heuristics**. This keeps latency
and complexity low while still enabling useful alerts.

```
[CCTV/RTSP] -> [YOLO detection] -> [Centroid tracking]
                         \-> [Feeder/Waterer proxies]
                         \-> [Activity metrics] -> [Z-score alerts]
                                             \-> JSONL events + daily summary
```

**File tree (core):**
```
livestock-monitoring-ai/
  farmvision/
    __init__.py
    anomalies.py
    cli.py
    config.py
    detection.py
    io_utils.py
    metrics.py
    pipeline.py
    tracking.py
  tools/
    sample_for_labeling.py
  tests/
    test_alerts.py
  README.md
  requirements.txt
  pyproject.toml
  .pre-commit-config.yaml
```

## 2) Working Pipeline

### Features
- **Input**: video file or RTSP URL
- **Detection**: goats, chickens, feeder, waterer, lying proxy
- **Tracking**: per-animal IDs (centroid tracker)
- **Metrics** per animal:
  - activity level (avg motion)
  - time-at-feeder proxy (head-down-at-feeder via centroid overlap)
  - time-at-water proxy
  - prolonged inactivity flag
  - crowding/heat-stress proxy (density spikes)
- **Anomaly detection**: rolling baseline (last N minutes) + z-score alerts
- **Outputs**:
  - annotated video (toggle)
  - JSONL events
  - daily summary JSON

### Setup (venv)

```bash
cd livestock-monitoring-ai
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install black ruff pytest pre-commit
pre-commit install
```

### Run

```bash
python -m farmvision.cli \
  --input /path/to/video.mp4 \
  --model /path/to/yolo-goat-chicken.pt \
  --output outputs
```

**RTSP example:**
```bash
python -m farmvision.cli \
  --input rtsp://user:pass@camera-ip/stream \
  --model /path/to/yolo-goat-chicken.pt \
  --output outputs \
  --no-annotate
```

**Outputs:**
```
outputs/
  annotated.mp4   (optional)
  events.jsonl
  daily_summary.json
```

### Event JSONL schema (example)
```json
{"timestamp": "2024-07-06T12:01:02Z", "alert_type": "low_activity", "animal_id": 12, "message": "Activity dropped vs baseline; potential illness risk."}
```

## 3) Data Labeling Starter

### Frame sampling for labeling
```bash
python tools/sample_for_labeling.py \
  --input /path/to/video.mp4 \
  --output dataset/raw_frames \
  --every-seconds 5 \
  --max-frames 500
```

### Minimal dataset schema
```
dataset/
  raw_frames/
  images/
  labels/
  train/
    images/
    labels/
  val/
    images/
    labels/
```

### Label Studio / CVAT guidance
- Export in **YOLO format** (images + txt labels).
- Keep consistent class order:
  1. goat
  2. chicken
  3. feeder
  4. waterer
  5. lying

## 4) Training Plan (YOLO Fine-Tuning)

**Minimum viable taxonomy**:
- `goat`, `chicken`, `feeder`, `waterer`, `lying`

**Steps**:
1. Collect ~2-5k labeled frames per species and key object.
2. Start with `yolov8n.pt` or `yolov8s.pt` backbone.
3. Train with augmentation for dust/low light (HSV, blur, noise).
4. Evaluate with **mAP@50** and farm KPIs:
   - detection recall for goats/chickens
   - feeder/waterer detection recall
   - false alarms per day (alerts)

**Command (example):**
```bash
yolo detect train data=data.yaml model=yolov8n.pt imgsz=640 epochs=50
```

## 5) Tests

```bash
pytest
```

## 6) Next Steps

- Replace centroid tracker with ByteTrack/DeepSORT for occlusions.
- Add night-vision augmentation and IR-specific labeling.
- Introduce temporal models for gait anomalies.
- Integrate MQTT for farm IoT sensors.

---

If you want, I can add a Docker Compose setup or a lightweight dashboard in a
future iteration.

## Phase Addendum: Backend + Mobile Scaffolding

This repo now includes a **Phase 1** backend scaffold (PostgreSQL schema, OpenAPI,
and a minimal FastAPI service + Redis/Postgres docker-compose) and **Phase 3**
mobile dashboard stubs for alerts and map views.

**Backend quickstart**:
```bash
cd livestock-monitoring-ai/backend
docker compose up
```

**Cattle detection helper**:
```bash
python ai/detect_cattle.py --input /path/to/video.mp4 --model yolov8n.pt --class-name cow
```

## Phase Addendum: PWA, IoT, and Automation

**PWA Manifest + Service Worker (Workbox)** live in `pwa/` for Android-friendly
installability and offline caching of the dashboard and control panel.

**Trusted Web Activity (TWA)** Gradle config is in `backend/android/build.gradle`
as a starting point for Play Store packaging.

**MQTT Broker** (Mosquitto) local stack:
```bash
docker compose -f backend/iot/mqtt-compose.yml up
```

**Digital twin schema** for farm sectors lives at
`backend/digital_twin.schema.json`.

**Automation scripts**:
- `tools/automation_temp_control.py` listens to temperature sensors and triggers
  cooling misters + high-priority alerts when average temperature > 30°C.
- `tools/feeding_scheduler.py` generates a simple feeding plan based on weight
  gain and target daily growth.

## Phase Addendum: Edge + Offline Server + Cloud Sync

**Edge (Raspberry Pi)**:
- Export YOLOv8n to INT8 TFLite: `tools/edge/export_yolo_tflite.py`
- TFLite runtime inference at 1 FPS: `tools/edge/tflite_inference.py`
- 1-hour heatmap tracking utility: `tools/edge/heatmap.py`

**Local server**:
- Initialize SQLite DB: `tools/local/init_local_db.py`
- LAN dashboard (Flask, auto-refresh every 5s): `tools/local/dashboard_app.py`
- Raspberry Pi hotspot setup: `tools/local/setup_hotspot.sh`

**Cloud sync**:
- Batch uploader with RSSI gating: `tools/cloud/batch_uploader.py`
