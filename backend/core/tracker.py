import time
from dataclasses import dataclass, field
from typing import Dict, List

# COCO class IDs → vehicle type label
VEHICLE_CLASSES = {2: "Car", 5: "Bus", 7: "Truck"}


@dataclass
class TrackInfo:
    tag: str
    track_id: int
    vehicle_type: str
    first_seen: float
    last_seen: float
    active: bool = True
    confidence: float = 0.0


class TrackRegistry:
    """Assigns persistent human-readable tags to ByteTrack track IDs."""

    def __init__(self):
        self._registry: Dict[int, TrackInfo] = {}
        self._counters: Dict[str, int] = {"Car": 0, "Bus": 0, "Truck": 0}

    def update(self, track_id: int, confidence: float, class_id: int) -> TrackInfo:
        now = time.time()
        if track_id not in self._registry:
            vtype = VEHICLE_CLASSES.get(class_id, "Vehicle")
            self._counters[vtype] = self._counters.get(vtype, 0) + 1
            self._registry[track_id] = TrackInfo(
                tag=f"{vtype}_{self._counters[vtype]:03d}",
                track_id=track_id,
                vehicle_type=vtype,
                first_seen=now,
                last_seen=now,
                confidence=confidence,
            )
        else:
            info = self._registry[track_id]
            info.last_seen = now
            info.confidence = confidence
            info.active = True
        return self._registry[track_id]

    def mark_inactive(self, active_ids: set):
        for track_id, info in self._registry.items():
            info.active = track_id in active_ids

    def get_stats(self) -> dict:
        tracks = list(self._registry.values())
        active_tracks = [t for t in tracks if t.active]
        return {
            "active_count": len(active_tracks),
            "total_seen": len(tracks),
            "car_count": sum(1 for t in active_tracks if t.vehicle_type == "Car"),
            "bus_count": sum(1 for t in active_tracks if t.vehicle_type == "Bus"),
            "truck_count": sum(1 for t in active_tracks if t.vehicle_type == "Truck"),
            "tracks": [
                {
                    "tag": t.tag,
                    "track_id": t.track_id,
                    "vehicle_type": t.vehicle_type,
                    "active": t.active,
                    "first_seen": t.first_seen,
                    "last_seen": t.last_seen,
                    "confidence": t.confidence,
                }
                for t in tracks
            ],
        }
