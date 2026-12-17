import copy
import json
from pathlib import Path

import streamlit as st

DATA_PATH = Path(__file__).resolve().parent / "mock_data.json"


def load_data() -> dict:
    with DATA_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def apply_tamper_simulation(data: dict) -> dict:
    tampered = copy.deepcopy(data)
    tampered["model"]["signature_valid"] = False
    tampered["events"].insert(
        0,
        {
            "time": "2026-12-04T16:50:00Z",
            "type": "TAMPER_DETECTED",
            "detail": "Simulated ML-DSA signature mismatch on model weights",
            "severity": "critical",
        },
    )
    return tampered


def main() -> None:
    st.set_page_config(page_title="PQ-EdgeOps Dashboard", layout="wide")
    st.title("PQ-EdgeOps — Post-Quantum Edge Telemetry")

    st.sidebar.header("Simulation Controls")
    simulate_tamper = st.sidebar.toggle("Simulate Tamper Attack", value=False)

    data = load_data()
    if simulate_tamper:
        data = apply_tamper_simulation(data)

    device = data["device"]
    model = data["model"]
    metrics = data["metrics"]
    events = data["events"]

    tab_overview, tab_model, tab_events, tab_perf = st.tabs(
        ["Overview", "Model & Signature", "Security Events", "Performance"]
    )

    with tab_overview:
        st.subheader("Device Status")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Device ID", device["id"])
        c2.metric("Online", "Yes" if device["online"] else "No")
        c3.metric("Temperature", f"{device['temp_c']} °C")
        c4.metric("Throttled", "Yes" if device["throttled"] else "No")

        if not model["signature_valid"]:
            st.error("ALERT: Model signature verification failed!")
        else:
            st.success("All post-quantum integrity checks passing.")

    with tab_model:
        st.subheader("Model & Post-Quantum Signature")
        m1, m2, m3 = st.columns(3)
        m1.metric("Model Version", model["version"])
        m2.metric("Signature Valid", "Valid" if model["signature_valid"] else "INVALID")
        m3.metric("Updated At", model["updated_at"])

    with tab_events:
        st.subheader("Security Events")
        severities = ["all", "info", "warning", "critical"]
        selected_severity = st.selectbox("Filter by Severity", severities, index=0)

        filtered = (
            events
            if selected_severity == "all"
            else [e for e in events if e["severity"] == selected_severity]
        )
        if filtered:
            st.dataframe(filtered, use_container_width=True)
        else:
            st.info("No events match the selected severity.")

    with tab_perf:
        st.subheader("Performance & Latency")
        p1, p2 = st.columns(2)
        p1.metric("Inference Latency", f"{metrics['inference_ms']} ms")
        p2.metric("PQ Handshake Latency", f"{metrics['handshake_ms']} ms")

        chart_data = {
            "Inference (ms)": [metrics["inference_ms"], metrics["inference_ms"] * 1.05, metrics["inference_ms"] * 0.96, metrics["inference_ms"]],
            "Handshake (ms)": [metrics["handshake_ms"], metrics["handshake_ms"] * 1.1, metrics["handshake_ms"] * 0.92, metrics["handshake_ms"]],
        }
        st.line_chart(chart_data)


if __name__ == "__main__":
    main()
