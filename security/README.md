# PQ-EdgeOps - Security (pqc_core v0.1)

Post-Quantum Cryptography library for PQ-EdgeOps:
- **ML-KEM-768 (FIPS 203)**: Key exchange (`pqc_core/kem.py`) - Mohamed Farag
- **ML-DSA-65 (FIPS 204)**: Digital signatures (`pqc_core/sig.py`) - Mahmoud Heshmat

## Setup & Test
- Create venv: `python3 -m venv .venv && source .venv/bin/activate`
- Install deps: `pip install liboqs-python pytest`
- Run tests: `python -m pytest`
- Run benchmark: `PYTHONPATH=. python bench.py`
