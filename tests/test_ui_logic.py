"""Tests for ui/dashboard_logic.py (no Streamlit needed)."""
import pathlib
import sys
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "ui"))
import dashboard_logic as logic  # noqa: E402

NOW = datetime(2026, 12, 23, 12, 0, 5, tzinfo=timezone.utc)


def test_load_data_has_the_contract_sections():
    data = logic.load_data()
    assert {"device", "model", "metrics", "events"} <= set(data)


def test_tamper_simulation_does_not_modify_the_original():
    data = logic.load_data()
    before = (data["model"]["signature_valid"], len(data["events"]))
    tampered = logic.apply_tamper_simulation(data, now=NOW)
    assert (data["model"]["signature_valid"], len(data["events"])) == before
    assert tampered["model"]["signature_valid"] is False
    assert len(tampered["events"]) == before[1] + 1


def test_tamper_event_uses_the_given_time_and_is_critical():
    event = logic.apply_tamper_simulation(logic.load_data(), now=NOW)["events"][-1]
    assert event["type"] == "TAMPER_DETECTED" and event["severity"] == "critical"
    assert event["time"] == "2026-12-23T12:00:05Z"


def test_utc_now_iso_converts_other_time_zones():
    cairo = datetime.fromisoformat("2026-12-23T14:00:05+02:00")
    assert logic.utc_now_iso(cairo) == "2026-12-23T12:00:05Z"


def test_filter_events_by_severity_newest_first():
    data = logic.apply_tamper_simulation(logic.load_data(), now=NOW)
    everything = logic.filter_events(data["events"], "all")
    assert everything[0]["type"] == "TAMPER_DETECTED"                      # newest first
    assert [e["time"] for e in everything] == sorted((e["time"] for e in everything), reverse=True)
    assert all(e["severity"] == "warning" for e in logic.filter_events(data["events"], "warning"))
    assert len(logic.filter_events(data["events"], "critical")) == 1


def test_filter_events_unknown_severity_is_empty():
    assert logic.filter_events(logic.load_data()["events"], "nope") == []


def test_prediction_is_optional():
    assert logic.prediction_of({"device": {}}) is None
    pred = logic.prediction_of(logic.load_data())
    assert pred is None or {"defect", "confidence"} <= set(pred)
