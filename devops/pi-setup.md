# Raspberry Pi 4 setup and first measurements

Status: NOT DONE YET. The Raspberry Pi has not been available. Every value below marked TBD must be
filled from the real device. A laptop, a VM or any x86_64 machine is NOT a Pi and must not be recorded as one.
If the Pi is late, rehearse everything on an Ubuntu VM and say so in the table.

## 1. Install the OS (on your laptop)

1. Install Raspberry Pi Imager, choose the device Raspberry Pi 4.
2. OS: Raspberry Pi OS Lite (64-bit). No desktop, it leaves more memory for the model.
3. In the Imager settings: hostname `pi-pq`, enable SSH, create a user with a STRONG password, enter the Wi-Fi.
   Never write the password in the repo.
4. Use a heatsink or fan and the official power supply: a hot Pi slows itself down (throttling) and ruins measurements.

## 2. Connect and record the facts

    ssh <user>@pq-pi.local
    sudo apt update && sudo apt full-upgrade -y
    # copy devops/pi_check.sh to the Pi (or clone the repo there), then:
    bash pi_check.sh

`pi_check.sh` must print `architecture: aarch64`. Paste the main lines in the table of section 5. Send the
OpenSSL version to the networking team (it decides the plan in docs/network-decision.md).

## 3. Run the inference service on the Pi

    sudo apt install -y git
    curl -fsSL https://get.docker.com -o get-docker.sh && sudo sh get-docker.sh
    sudo usermod -aG docker $USER      # then log out and log in again
    git clone https://github.com/muhamednaji/PQ-EdgeOps.git && cd PQ-EdgeOps
    bash devops/docker_smoke_test.sh

The script builds the image on the Pi (arm64, a few minutes the first time), runs it, calls /health and
/predict, and prints PASS. You can also check by hand: `curl http://pq-pi.local:8000/health` from the laptop
after `docker run -d -p 8000:8000 pq-edgeops-ai`.

## 4. Measure inference latency on the Pi

    python3 -m venv .venv && . .venv/bin/activate
    pip install onnxruntime numpy
    vcgencmd measure_temp; vcgencmd get_throttled          # before
    python ai/measure_latency.py ai/models/neu_mobilenetv2_int8.onnx 1
    python ai/measure_latency.py ai/models/neu_mobilenetv2.onnx 1
    python ai/measure_latency.py ai/models/neu_mobilenetv2_int8.onnx 4
    vcgencmd measure_temp; vcgencmd get_throttled          # after: 0x0 means no throttling

If `get_throttled` is not `0x0`, cool the Pi and repeat: that measurement is not valid.

## 5. Results (fill from the real Pi)

| Item | Value |
|---|---|
| Pi model / RAM | TBD |
| OS (os-release) | TBD |
| Architecture (`uname -m`) | TBD (must be aarch64) |
| OpenSSL version | TBD |
| Docker build and smoke test | TBD (PASS / error) |
| Temperature before / after | TBD |
| `get_throttled` after | TBD |
| int8 latency, 1 thread (median / p95 ms) | TBD |
| float32 latency, 1 thread (median / p95 ms) | TBD |
| int8 latency, 4 threads (median / p95 ms) | TBD |

Laptop reference (not the Pi): float32 median 20.39 ms with 1 thread, 11.92 ms with 4 threads (see ai/README.md).
