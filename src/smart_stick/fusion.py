"""Sensor fusion combining YOLOv5 detections with ultrasonic and IR readings."""

from __future__ import annotations

from typing import List

from .models import Detection, Direction, Hazard, SensorReading, Severity

# Rough relative hazard weights for common outdoor/indoor obstacles.
CLASS_RISK_WEIGHTS = {
    "car": 1.35,
    "bus": 1.40,
    "truck": 1.40,
    "motorcycle": 1.30,
    "bicycle": 1.20,
    "stairs": 1.35,
    "pothole": 1.35,
    "person": 1.05,
    "pole": 1.10,
    "chair": 0.95,
    "bench": 0.95,
}


def classify_direction(x_center: float) -> Direction:
    """Map normalized horizontal bounding-box center to directional audio zone."""
    if x_center < 0.35:
        return "left"
    if x_center > 0.65:
        return "right"
    return "ahead"


def estimate_distance_cm(box_height: float, fallback_cm: float = 250.0) -> float:
    """Monocular proxy estimating obstacle distance from relative box height."""
    clamped = max(0.05, min(0.95, box_height))
    proxy = 85.0 / clamped
    return round(min(proxy, max(fallback_cm, 40.0) if fallback_cm > 0 else 400.0), 1)


def severity_for_distance(distance_cm: float) -> Severity:
    if distance_cm <= 100.0:
        return "critical"
    if distance_cm <= 220.0:
        return "warning"
    return "advisory"


def fuse_hazards(
    detections: List[Detection],
    sensors: SensorReading,
    min_confidence: float = 0.45,
) -> List[Hazard]:
    """Fuse camera detections and ultrasonic/IR sensors into prioritized hazards."""
    hazards: List[Hazard] = []

    # 1. Immediate IR sensor trigger (close-range / step-drop hazard override)
    if sensors.ir_obstacle_detected:
        dist = min(sensors.ultrasonic_cm, 60.0) if sensors.ultrasonic_cm > 0 else 40.0
        hazards.append(
            Hazard(
                label="immediate obstacle",
                direction="ahead",
                distance_cm=round(dist, 1),
                severity="critical",
                source="ir_sensor",
                priority_score=round(10.0, 2),
            )
        )

    # 2. Ultrasonic close-range obstacle even if camera misses/occludes it
    if 0 < sensors.ultrasonic_cm <= 180.0 and not any(
        classify_direction(d.x_center) == "ahead" and d.confidence >= min_confidence
        for d in detections
    ):
        sev = severity_for_distance(sensors.ultrasonic_cm)
        hazards.append(
            Hazard(
                label="obstacle",
                direction="ahead",
                distance_cm=round(sensors.ultrasonic_cm, 1),
                severity=sev,
                source="ultrasonic",
                priority_score=round(300.0 / max(sensors.ultrasonic_cm, 20.0), 2),
            )
        )

    # 3. Vision detections refined with ultrasonic distance when centered ahead
    for det in detections:
        if det.confidence < min_confidence:
            continue
        direction = classify_direction(det.x_center)
        vision_dist = estimate_distance_cm(det.box_height)
        if direction == "ahead" and sensors.ultrasonic_cm > 0:
            # Blend ultrasonic ground truth with monocular proxy, never diluting a closer reading.
            blended = 0.7 * sensors.ultrasonic_cm + 0.3 * vision_dist
            distance_cm = round(min(sensors.ultrasonic_cm, blended), 1)
            source = "yolov5+ultrasonic"
        else:
            distance_cm = vision_dist
            source = "yolov5"

        weight = CLASS_RISK_WEIGHTS.get(det.label.lower(), 1.0)
        zone_boost = 1.25 if direction == "ahead" else 1.0
        priority = round((250.0 / max(distance_cm, 20.0)) * weight * zone_boost * det.confidence, 2)
        hazards.append(
            Hazard(
                label=det.label.lower(),
                direction=direction,
                distance_cm=distance_cm,
                severity=severity_for_distance(distance_cm),
                source=source,
                priority_score=priority,
            )
        )

    hazards.sort(key=lambda h: h.priority_score, reverse=True)
    return hazards
