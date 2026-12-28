"""Data models for the Smart Blind Stick edge-AI navigation pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Optional

Direction = Literal["left", "ahead", "right"]
Severity = Literal["critical", "warning", "advisory"]


@dataclass(frozen=True)
class Detection:
    """Normalized YOLOv5-style object detection output."""

    label: str
    confidence: float
    x_center: float  # Normalized [0.0, 1.0] across frame width
    box_height: float  # Normalized [0.0, 1.0] proxy for closeness


@dataclass(frozen=True)
class SensorReading:
    """Hardware reading from ultrasonic rangefinder and IR proximity sensor."""

    ultrasonic_cm: float
    ir_obstacle_detected: bool = False


@dataclass(frozen=True)
class Hazard:
    """Fused obstacle hazard with direction, estimated distance, and risk severity."""

    label: str
    direction: Direction
    distance_cm: float
    severity: Severity
    source: str
    priority_score: float


@dataclass(frozen=True)
class AlertCommand:
    """Actionable directional audio cue sent to the TTS/buzzer speaker."""

    message: str
    severity: Severity
    direction: Direction
    distance_cm: float


@dataclass(frozen=True)
class FrameResult:
    """End-to-end output for one processed frame + sensor cycle."""

    latency_ms: float
    within_budget: bool
    hazards: list[Hazard]
    alert: Optional[AlertCommand]
