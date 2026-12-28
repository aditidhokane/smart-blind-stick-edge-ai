# Smart Blind Stick — Edge-AI Assistive Navigation Pipeline

Software architecture and hardware-free simulation pipeline for the **Smart Blind Stick** published research project: fusing **YOLOv5-style object detections**, **ultrasonic rangefinder readings**, and **IR proximity triggers** into prioritized, cooldown-throttled directional audio alerts within a **200ms edge latency budget**.

> **Note:** On Raspberry Pi hardware, camera frames are fed through YOLOv5, distance readings come from an HC-SR04 ultrasonic + IR sensor pair, and `AudioOutput` connects to `pyttsx3`/`espeak`. This repository includes a hardware-free simulation CLI (`smart_stick.cli`) so reviewers can test the fusion and alert pipeline on any laptop.

## Architecture

```mermaid
flowchart LR
    CAM["Camera + YOLOv5"] --> F["Sensor Fusion & Risk Scorer"]
    US["Ultrasonic Rangefinder"] --> F
    IR["IR Proximity Sensor"] --> F
    F --> A["Alert Manager (Cooldown Gating)"]
    A --> TTS["Directional Audio Alerts"]
```

## Highlights

- **Redundant Sensor Fusion**: Blends YOLOv5 bounding-box distance proxies with ultrasonic rangefinder depth ahead, plus immediate IR critical overrides.
- **Directional Risk Scoring**: Maps horizontal coordinates to `left` / `ahead` / `right`, boosts frontal path hazards, and weights vehicle/drop-off classes higher.
- **Alert Throttling**: Prevents audio fatigue with per-direction cooldowns while halving cooldown time for `critical` hazards.
- **Latency Budgeting**: Tracks per-frame fusion/gating latency against the `200ms` real-time target.

## Quickstart

```bash
git clone https://github.com/aditidhokane/smart-blind-stick-edge-ai.git
cd smart-blind-stick-edge-ai
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Run hardware-free sidewalk scenario simulation
PYTHONPATH=src python3 -m smart_stick.cli
```

## Running Tests

```bash
PYTHONPATH=src pytest -v
```

## Recognition

- Published Research Paper (National / International Journal)
- Presented at 2 Academic Conferences
- Project Competition Award — Sanjivani University

## Author

**Aditi Dhokane** — AI Engineer · [Portfolio](https://aditidhokane.github.io/) · [LinkedIn](https://www.linkedin.com/in/aditi-dhokane-b09431298/)
