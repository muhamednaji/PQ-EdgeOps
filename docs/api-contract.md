# PQ-EdgeOps API Contract (Round-1)

This document defines the exact JSON telemetry and status payload exchanged between the edge node, cryptographic verification layer, and the PQ-EdgeOps dashboard.

## JSON Schema

```json
{
  "device": {
    "id": "edge-node-01",
    "online": true,
    "temp_c": 52.4,
    "throttled": false
  },
  "model": {
    "version": "v1.4.2-pq",
    "signature_valid": true,
    "updated_at": "2026-12-04T16:30:00Z"
  },
  "metrics": {
    "inference_ms": 18.7,
    "handshake_ms": 4.2
  },
  "prediction": {
    "defect": "scratches",
    "confidence": 0.93
  },
  "events": [
    {
      "time": "2026-12-04T16:30:01Z",
      "type": "HANDSHAKE_OK",
      "detail": "ML-KEM-768 session established with gateway",
      "severity": "info"
    }
  ]
}
```

### Top-Level Objects

- `device` (object): Edge hardware identity and thermal/health state.
  - `id` (string): Unique edge device identifier.
  - `online` (boolean): Whether the device is currently reachable.
  - `temp_c` (number): SoC/board temperature in degrees Celsius.
  - `throttled` (boolean): Whether thermal or power throttling is active.
- `model` (object): Deployed ML model metadata and post-quantum signature state.
  - `version` (string): Semantic or tagged model version string.
  - `signature_valid` (boolean): Result of ML-DSA (Dilithium) signature verification.
  - `updated_at` (string, ISO-8601 UTC): Timestamp of the last model update or verification.
- `metrics` (object): Runtime performance measurements.
  - `inference_ms` (number): Latest inference latency in milliseconds.
  - `handshake_ms` (number): Latest post-quantum TLS/KEM handshake latency in milliseconds.
- `prediction` (object, OPTIONAL): Last result of the inference service (`POST /predict` in `ai/service/app.py`).
  - `defect` (string): One of the 6 NEU-CLS classes (`crazing`, `inclusion`, `patches`, `pitted_surface`, `rolled-in_scale`, `scratches`).
  - `confidence` (number, 0 to 1): Softmax probability of the predicted class.
- `events` (array of objects): Chronological list of security and operational events.
  - `time` (string, ISO-8601 UTC): Event timestamp.
  - `type` (string): Standard event type identifier.
  - `detail` (string): Human-readable description of the event.
  - `severity` (string): One of `info`, `warning`, `critical`.

## Field Ownership Table

| Section | Field | Owner | Update Trigger |
| :--- | :--- | :--- | :--- |
| `device` | `id` | Device Provisioning | Static at provisioning |
| `device` | `online` | Health Monitor | Heartbeat / liveness probe |
| `device` | `temp_c` | Hardware Telemetry | Periodic sensor poll |
| `device` | `throttled` | Hardware Telemetry | Thermal/power state change |
| `model` | `version` | Model Updater | OTA model deployment |
| `model` | `signature_valid` | PQ Verifier (ML-DSA) | Model load / periodic attestation |
| `model` | `updated_at` | Model Updater | OTA model deployment |
| `metrics` | `inference_ms` | Inference Runtime | Per-inference / rolling window |
| `metrics` | `handshake_ms` | PQ Transport (ML-KEM) | Session establishment |
| `prediction` | `defect`, `confidence` | Inference Runtime (AI service) | Per-inference (optional field) |
| `events` | `time`, `type`, `detail`, `severity` | Security & Ops Logger | Any security or lifecycle event |

## Standard Event Types

| Event Type | Default Severity | Description |
| :--- | :--- | :--- |
| `HANDSHAKE_OK` | `info` | Post-quantum key exchange (ML-KEM) succeeded. |
| `MODEL_VERIFIED` | `info` | Model artifact signature (ML-DSA) verified successfully. |
| `TAMPER_DETECTED` | `critical` | Model hash or signature verification failed. |
| `DOWNGRADE_BLOCKED` | `warning` | Attempted rollback to an older model version or classical cipher was rejected. |
| `UNTRUSTED_KEY` | `critical` | Signature presented by an unknown or revoked public key. |
| `THERMAL_THROTTLE` | `warning` | Device temperature exceeded threshold and throttling engaged. |
| `DEVICE_OFFLINE` | `critical` | Edge device missed heartbeat window. |
