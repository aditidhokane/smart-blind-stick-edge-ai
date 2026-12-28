"""End-to-end edge-AI assistive navigation pipeline with latency budgeting."""

from __future__ import annotations

import time
from typing import List, Optional

from .alerts import AlertManager
from .fusion import fuse_hazards
from .models import Detection, FrameResult, SensorReading


class AssistivePipeline:
    """Runs sensor fusion, hazard prioritization, and alert gating per cycle."""

    def __init__(
        self,
        latency_budget_ms: float = 200.0,
        min_confidence: float = 0.45,
        alert_manager: Optional[AlertManager] = None,
    ) -> None:
        self.latency_budget_ms = latency_budget_ms
        self.min_confidence = min_confidence
        self.alert_manager = alert_manager or AlertManager()

    def process_frame(
        self,
        detections: List[Detection],
        sensors: SensorReading,
        timestamp_sec: Optional[float] = None,
    ) -> FrameResult:
        start = time.perf_counter()
        hazards = fuse_hazards(detections, sensors, min_confidence=self.min_confidence)
        now = timestamp_sec if timestamp_sec is not None else time.monotonic()
        alert = self.alert_manager.select_alert(hazards, now_sec=now)
        latency_ms = round((time.perf_counter() - start) * 1000, 3)

        return FrameResult(
            latency_ms=latency_ms,
            within_budget=latency_ms <= self.latency_budget_ms,
            hazards=hazards,
            alert=alert,
        )
