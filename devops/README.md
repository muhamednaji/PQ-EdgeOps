# DevOps

| Path | What it is |
|---|---|
| `infra/compose.dev.yml`, `infra/Dockerfile.mlflow` | MLflow tracking server + model registry. Start: `docker compose -f devops/infra/compose.dev.yml up -d --build`, open http://localhost:5000 |
| `infra/smoke_check.py` | Logs a fake run and a file to MLflow (needs `pip install mlflow`) |
| `hello/` | Tiny container used to test Docker |
| `docker_smoke_test.sh` | Builds `ai/Dockerfile`, runs the inference service, tests /health and /predict. Run from the repo root |
| `service_smoke_test.py` | The test that the script above runs; also works against a local uvicorn: `python devops/service_smoke_test.py http://localhost:8000` |
| `pi_check.sh` | Records OS, architecture, OpenSSL, temperature and throttling of a Raspberry Pi |
| `pi-setup.md` | Raspberry Pi installation steps and the results table (still TBD until the Pi is available) |

CI (`.github/workflows/ci.yml`) runs flake8 and pytest on every pull request to `dev`.
