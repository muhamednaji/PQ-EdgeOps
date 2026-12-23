import pandas as pd
import streamlit as st

from dashboard_logic import (
    SEVERITIES,
    apply_tamper_simulation,
    filter_events,
    load_data,
    prediction_of,
)


def main() -> None:
    st.set_page_config(page_title="PQ-EdgeOps Dashboard", layout="wide")
    st.title("PQ-EdgeOps — Post-Quantum Edge Telemetry")
    st.caption("Sample data from ui/mock_data.json (same format as docs/api-contract.md). Not live yet.")

    st.sidebar.header("Simulation Controls")
    simulate_tamper = st.sidebar.toggle("Simulate Tamper Attack", value=False)

    data = load_data()
    if simulate_tamper:
        data = apply_tamper_simulation(data)

    device = data["device"]
    model = data["model"]
    metrics = data["metrics"]
    events = data["events"]
    prediction = prediction_of(data)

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

        if prediction:
            st.subheader("Last Prediction")
            p1, p2 = st.columns(2)
            p1.metric("Defect", prediction["defect"])
            p2.metric("Confidence", f"{prediction['confidence'] * 100:.1f} %")

    with tab_model:
        st.subheader("Model & Post-Quantum Signature")
        m1, m2, m3 = st.columns(3)
        m1.metric("Model Version", model["version"])
        m2.metric("Signature Valid", "Valid" if model["signature_valid"] else "INVALID")
        m3.metric("Updated At", model["updated_at"])

    with tab_events:
        st.subheader("Security Events")
        selected = st.selectbox("Filter by Severity", ["all"] + SEVERITIES, index=0)
        filtered = filter_events(events, selected)
        if filtered:
            st.dataframe(pd.DataFrame(filtered), hide_index=True)
        else:
            st.info("No events match the selected severity.")

    with tab_perf:
        st.subheader("Performance & Latency")
        p1, p2 = st.columns(2)
        p1.metric("Inference Latency", f"{metrics['inference_ms']} ms")
        p2.metric("PQ Handshake Latency", f"{metrics['handshake_ms']} ms")

        # Only the real values from the data. No invented history.
        st.bar_chart(
            pd.DataFrame(
                {"ms": [metrics["inference_ms"], metrics["handshake_ms"]]},
                index=["Inference", "PQ handshake"],
            )
        )
        st.caption("Latest values only. A time series needs history from the device, which the contract does not carry yet.")


if __name__ == "__main__":
    main()
