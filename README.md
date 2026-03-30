# Vehicle Tracker

Real-time vehicle detection and tracking system for RTSP camera streams. Detects **cars**, **buses**, and **trucks** using YOLOv8 + ByteTrack, and streams annotated video with live counting to a web dashboard.

---

## Features

- **Multi-stream support** — monitor multiple RTSP cameras simultaneously
- **Vehicle detection** — detects cars, buses, and trucks using YOLOv8 nano
- **Persistent tracking** — ByteTrack assigns consistent IDs across frames (Car_001, Bus_002, etc.)
- **Live counting** — real-time breakdown of active vehicles by type
- **Auto-reconnect** — automatically reconnects to streams that drop
- **Persistent config** — streams saved to disk, restored on restart
- **Fully containerized** — runs with a single command via Docker Compose

---

## How It Works

```
RTSP Stream
    │
    ▼
[OpenCV VideoCapture]        ← connects to camera, reads frames
    │
    ▼
[YOLOv8n Detection]          ← detects car / bus / truck (COCO classes 2, 5, 7)
    │
    ▼
[ByteTrack]                  ← assigns persistent track IDs across frames
    │
    ▼
[TrackRegistry]              ← maps IDs → human-readable tags (Car_001, Bus_001…)
    │
    ▼
[Frame Annotation]           ← draws colored bounding boxes + labels on frame
    │                           Car=green · Bus=orange · Truck=cyan
    ▼
[JPEG → base64 encode]       ← compress frame for WebSocket transmission
    │
    ▼
[WebSocket @ ~20fps]         ← pushes frame + stats JSON to all clients
    │
    ▼
[React Dashboard]            ← displays live video + per-type vehicle counts
```

---

## Tech Stack

### Backend
| Library | Version | Purpose |
|---|---|---|
| FastAPI | 0.111.0 | REST API + WebSocket server |
| Uvicorn | 0.30.1 | ASGI server |
| Ultralytics (YOLOv8) | 8.2.18 | Object detection model |
| OpenCV (headless) | 4.9.0.80 | Video I/O and frame annotation |
| PyTorch | 2.5.1 (CPU) | Inference runtime for YOLO |
| WebSockets | 12.0 | WebSocket support |
| Python | 3.11 | Runtime |

### Frontend
| Library | Version | Purpose |
|---|---|---|
| React | 18.3.1 | UI framework |
| Vite | 5.3.1 | Build tool |
| TailwindCSS | 3.4.4 | Styling |
| Lucide React | 0.395.0 | Icons |

### Infrastructure
| Tool | Purpose |
|---|---|
| Docker + Docker Compose | Full stack containerization |
| Nginx | Reverse proxy (port 80) |

---

## Detection Details

YOLOv8 nano (`yolov8n.pt`) runs on the COCO dataset. The following classes are detected:

| COCO Class ID | Vehicle | Bounding Box Color |
|---|---|---|
| 2 | Car | Green |
| 5 | Bus | Orange |
| 7 | Truck | Cyan |

Tracking is handled by **ByteTrack** — a multi-object tracking algorithm that maintains vehicle identity even through brief occlusions or frame drops.

Each detected vehicle gets a persistent tag for the lifetime of the stream session:
- `Car_001`, `Car_002`, …
- `Bus_001`, `Bus_002`, …
- `Truck_001`, `Truck_002`, …

---

## ByteTrack Configuration

Tunable via `backend/bytetrack.yaml` (applied on backend restart, no rebuild needed):

| Parameter | Value | Description |
|---|---|---|
| `track_high_thresh` | 0.30 | Min confidence to initiate a track |
| `track_low_thresh` | 0.05 | Low-score threshold for track recovery |
| `new_track_thresh` | 0.35 | Min confidence to start a brand-new track |
| `track_buffer` | 150 | Frames a track is held without detection (~5s at 30fps) |
| `match_thresh` | 0.85 | IoU threshold for matching detections to existing tracks |

---

## API Reference

### REST

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/streams` | List all streams with current stats |
| `POST` | `/api/streams` | Add a new RTSP stream `{ url, name }` |
| `DELETE` | `/api/streams/{id}` | Remove a stream |

### WebSocket

```
WS /ws/stream/{stream_id}
```

Pushes JSON at ~20fps:

```json
{
  "frame": "<base64 JPEG>",
  "stats": {
    "active_count": 3,
    "total_seen": 7,
    "car_count": 2,
    "bus_count": 1,
    "truck_count": 0,
    "tracks": [
      {
        "tag": "Car_001",
        "track_id": 1,
        "vehicle_type": "Car",
        "active": true,
        "first_seen": 1711234567.0,
        "last_seen": 1711234589.0,
        "confidence": 0.91
      }
    ]
  }
}
```

---

## Getting Started

### Requirements

- [Docker](https://docs.docker.com/get-docker/) + Docker Compose
- An RTSP stream URL (IP camera, NVR, etc.)

### Run

```bash
# Clone
git clone https://github.com/your-username/vehicle-tracker.git
cd vehicle-tracker

# Build and start all services
make build
```

Open **http://localhost** in your browser, click **Add Stream**, and enter your RTSP URL.

---

## Makefile Commands

```bash
make build            # Build images and start all services
make up               # Start without rebuilding
make down             # Stop all services
make restart          # Restart all services (no rebuild)

make rebuild-backend  # Rebuild and restart backend only
make rebuild-frontend # Rebuild and restart frontend only

make logs             # Tail logs from all services
make logs-backend     # Tail backend logs only
make logs-frontend    # Tail frontend logs only

make ps               # Show running container status
make tune             # Restart backend after editing bytetrack.yaml
make clean            # Remove containers, volumes, and images
```

---

## Project Structure

```
vehicle-tracker/
├── backend/
│   ├── core/
│   │   ├── pipeline.py        # RTSP capture + YOLO + ByteTrack loop
│   │   ├── tracker.py         # Per-vehicle ID and metadata registry
│   │   └── stream_manager.py  # Multi-stream lifecycle management
│   ├── main.py                # FastAPI app (REST + WebSocket)
│   ├── bytetrack.yaml         # ByteTrack hyperparameters
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   └── components/
│   │       ├── App.jsx              # Root, stream state management
│   │       ├── CommandCenter.jsx    # Live video feed + stats panel
│   │       ├── PersonList.jsx       # Active vehicle tracking list
│   │       ├── StreamSidebar.jsx    # Stream switcher
│   │       └── AddStreamModal.jsx   # Add stream form
│   └── Dockerfile
├── nginx/
│   └── nginx.conf             # Reverse proxy config
├── docker-compose.yml
└── Makefile
```
