# PQ-EdgeOps

Secure MLOps platform that deploys a compressed AI model on a Raspberry Pi 4 and protects the
whole model life cycle with post-quantum cryptography (ML-KEM-768 for key exchange, ML-DSA-65 for
signatures, both NIST standards).

## Repository layout

| Folder | Team | Content |
|---|---|---|
| `ai/` | AI | NEU-CLS defect classifier (ONNX fp32 + int8), inference service, evaluation, poisoning experiment |
| `security/` | Security | `pqc_core` library (ML-KEM / ML-DSA), tests, benchmarks |
| `network/` | Networking | TLS 1.3 baseline lab (hybrid handshake next) |
| `devops/` | DevOps | MLflow stack (`devops/infra`), CI, Docker |
| `ui/` | Testing & UI | Streamlit dashboard prototype with mock data |
| `docs/` | All | API contract, attack plan, network decision, contributing guide |
| `tests/` | All | pytest tests run by CI |

`benchmarks/`, `cloud-server/` and `edge-agent/` are empty placeholders for later phases.

## How we work

1. `git checkout dev && git pull`
2. `git checkout -b feat/<team-name>`
3. Commit, `git push -u origin feat/<team-name>`, open a Pull Request into **dev** (never `main`).
4. CI (flake8 + pytest) must pass and someone reviews before the merge.

Never commit `.env` files, private keys (`*.pem`, `*.key`), passwords, datasets or large files.
See `docs/CONTRIBUTING.md`.

## Run the tests

    pip install flake8 pytest numpy pillow onnxruntime fastapi httpx python-multipart
    pytest -q tests
