"""Directional audio alert formatting with per-direction cooldown throttling."""

from __future__ import annotations

from typing import Dict, Optional, Protocol

from .models import AlertCommand, Hazard


class AudioOutput(Protocol):
    """Pluggable speech output interface (e.g., pyttsx3 / espeak on Raspberry Pi)."""

    def speak(self, command: AlertCommand) -> None: ...


class ConsoleSpeaker:
    """Default hardware-free audio output adapter for simulation and logging."""

    def __init__(self) -> None:
        self.history: list[AlertCommand] = []

    def speak(self, command: AlertCommand) -> None:
        self.history.append(command)


def format_alert_message(hazard: Hazard) -> str:
    """Format a concise, actionable spoken alert for low-latency playback."""
    meters = hazard.distance_cm / 100.0
    dist_phrase = f"{int(hazard.distance_cm)} centimeters" if hazard.distance_cm < 100 else f"{meters:.1f} meters"
    prefix = "Stop! " if hazard.severity == "critical" else "Caution: " if hazard.severity == "warning" else ""
    dir_phrase = "ahead" if hazard.direction == "ahead" else f"on your {hazard.direction}"
    return f"{prefix}{hazard.label.capitalize()} {dir_phrase}, {dist_phrase}."


class AlertManager:
    """Throttles repeated audio alerts per direction while allowing critical overrides."""

    def __init__(self, cooldown_sec: float = 2.0, speaker: Optional[AudioOutput] = None) -> None:
        self.cooldown_sec = cooldown_sec
        self.speaker = speaker or ConsoleSpeaker()
        self._last_alert_time: Dict[str, float] = {}

    def select_alert(self, hazards: list[Hazard], now_sec: float) -> Optional[AlertCommand]:
        if not hazards:
            return None
        top = hazards[0]
        last_ts = self._last_alert_time.get(top.direction)

        # Critical hazards bypass half the cooldown for immediate safety feedback.
        effective_cooldown = self.cooldown_sec * 0.5 if top.severity == "critical" else self.cooldown_sec
        if last_ts is not None and (now_sec - last_ts) < effective_cooldown:
            return None

        cmd = AlertCommand(
            message=format_alert_message(top),
            severity=top.severity,
            direction=top.direction,
            distance_cm=top.distance_cm,
        )
        self._last_alert_time[top.direction] = now_sec
        self.speaker.speak(cmd)
        return cmd
