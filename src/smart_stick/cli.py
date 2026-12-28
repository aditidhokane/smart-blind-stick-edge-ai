"""Hardware-free simulation CLI demonstrating the Smart Blind Stick pipeline."""

from __future__ import annotations

from .models import Detection, SensorReading
from .pipeline import AssistivePipeline

SCENARIOS = [
    (
        "Clear walkway",
        0.0,
        [],
        SensorReading(ultrasonic_cm=380.0, ir_obstacle_detected=False),
    ),
    (
        "Person approaching on left",
        3.0,
        [Detection(label="person", confidence=0.88, x_center=0.22, box_height=0.52)],
        SensorReading(ultrasonic_cm=310.0, ir_obstacle_detected=False),
    ),
    (
        "Bicycle directly ahead",
        6.0,
        [
            Detection(label="chair", confidence=0.72, x_center=0.80, box_height=0.30),
            Detection(label="bicycle", confidence=0.91, x_center=0.50, box_height=0.62),
        ],
        SensorReading(ultrasonic_cm=130.0, ir_obstacle_detected=False),
    ),
    (
        "Close IR obstacle / curb hazard",
        9.0,
        [],
        SensorReading(ultrasonic_cm=55.0, ir_obstacle_detected=True),
    ),
]


def main() -> int:
    pipeline = AssistivePipeline(latency_budget_ms=200.0)
    print("Smart Blind Stick — Edge-AI Simulation Demo (budget: 200ms)\n")
    for label, ts, detections, sensors in SCENARIOS:
        result = pipeline.process_frame(detections, sensors, timestamp_sec=ts)
        print(f"[t={ts:.1f}s] {label} | latency={result.latency_ms:.3f}ms | within_budget={result.within_budget}")
        if result.alert:
            print(f"  AUDIO ({result.alert.severity.upper()}): {result.alert.message}")
        else:
            print("  AUDIO: (no alert — path clear or throttled)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
