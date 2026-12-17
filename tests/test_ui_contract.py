import json
import py_compile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOCK_DATA_PATH = ROOT / "ui" / "mock_data.json"
DASHBOARD_PATH = ROOT / "ui" / "dashboard.py"


def test_mock_data_matches_contract():
    data = json.loads(MOCK_DATA_PATH.read_text(encoding="utf-8"))

    # Top-level keys
    assert set(data.keys()) == {"device", "model", "metrics", "events"}

    # device
    device = data["device"]
    assert isinstance(device["id"], str)
    assert isinstance(device["online"], bool)
    assert isinstance(device["temp_c"], (int, float))
    assert isinstance(device["throttled"], bool)

    # model
    model = data["model"]
    assert isinstance(model["version"], str)
    assert isinstance(model["signature_valid"], bool)
    assert isinstance(model["updated_at"], str)

    # metrics
    metrics = data["metrics"]
    assert isinstance(metrics["inference_ms"], (int, float))
    assert isinstance(metrics["handshake_ms"], (int, float))

    # events
    events = data["events"]
    assert isinstance(events, list) and len(events) > 0
    for event in events:
        assert set(event.keys()) == {"time", "type", "detail", "severity"}
        assert isinstance(event["time"], str)
        assert isinstance(event["type"], str)
        assert isinstance(event["detail"], str)
        assert event["severity"] in {"info", "warning", "critical"}


def test_dashboard_compiles():
    py_compile.compile(str(DASHBOARD_PATH), doraise=True)
