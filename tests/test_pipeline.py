"""Tests for the Smart Blind Stick edge-AI navigation pipeline."""

from __future__ import annotations

from smart_stick import (
    AlertManager,
    AssistivePipeline,
    ConsoleSpeaker,
    Detection,
    SensorReading,
    classify_direction,
    fuse_hazards,
)


def test_direction_classification() -> None:
    assert classify_direction(0.15) == "left"
    assert classify_direction(0.50) == "ahead"
    assert classify_direction(0.85) == "right"


def test_ir_sensor_triggers_critical_override() -> None:
    hazards = fuse_hazards([], SensorReading(ultrasonic_cm=50.0, ir_obstacle_detected=True))
    assert hazards
    assert hazards[0].severity == "critical"
    assert hazards[0].source == "ir_sensor"


def test_ahead_vehicle_outranks_side_object() -> None:
    detections = [
        Detection(label="chair", confidence=0.80, x_center=0.85, box_height=0.35),
        Detection(label="car", confidence=0.90, x_center=0.50, box_height=0.60),
    ]
    hazards = fuse_hazards(detections, SensorReading(ultrasonic_cm=95.0))
    assert hazards[0].label == "car"
    assert hazards[0].direction == "ahead"
    assert hazards[0].severity == "critical"


def test_alert_cooldown_and_pipeline_latency_budget() -> None:
    speaker = ConsoleSpeaker()
    manager = AlertManager(cooldown_sec=3.0, speaker=speaker)
    pipeline = AssistivePipeline(latency_budget_ms=200.0, alert_manager=manager)

    det = [Detection(label="person", confidence=0.85, x_center=0.50, box_height=0.50)]
    r1 = pipeline.process_frame(det, SensorReading(ultrasonic_cm=150.0), timestamp_sec=0.0)
    r2 = pipeline.process_frame(det, SensorReading(ultrasonic_cm=150.0), timestamp_sec=1.0)
    r3 = pipeline.process_frame(det, SensorReading(ultrasonic_cm=150.0), timestamp_sec=4.0)

    assert r1.within_budget is True
    assert r1.alert is not None
    assert r2.alert is None  # throttled inside cooldown
    assert r3.alert is not None  # allowed after cooldown
    assert len(speaker.history) == 2
