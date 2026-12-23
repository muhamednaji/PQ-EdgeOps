"""Pure logic of the dashboard (no Streamlit), so it can be unit-tested in CI."""
import copy
import json
from datetime import datetime, timezone
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent / "mock_data.json"
SEVERITIES = ["info", "warning", "critical"]


def load_data(path=DATA_PATH) -> dict:
    with Path(path).open("r", encoding="utf-8") as f:
        return json.load(f)


def utc_now_iso(now=None) -> str:
    """ISO-8601 UTC timestamp with a trailing Z, as the contract requires."""
    now = now or datetime.now(timezone.utc)
    return now.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def apply_tamper_simulation(data: dict, now=None) -> dict:
    """Return a COPY of `data` as if the model signature check had just failed."""
    tampered = copy.deepcopy(data)
    tampered["model"]["signature_valid"] = False
    tampered["events"].append(
        {
            "time": utc_now_iso(now),
            "type": "TAMPER_DETECTED",
            "detail": "Simulated ML-DSA signature mismatch on model weights",
            "severity": "critical",
        }
    )
    return tampered


def filter_events(events: list, severity: str = "all") -> list:
    """Events of one severity (or all), newest first. The input list is not modified."""
    selected = events if severity == "all" else [e for e in events if e["severity"] == severity]
    return sorted(selected, key=lambda e: e["time"], reverse=True)


def prediction_of(data: dict):
    """The optional last prediction ({'defect': str, 'confidence': float}) or None."""
    return data.get("prediction")
