# AI component: steel surface defect classifier

Classifies a steel-surface image into one of 6 defect types (NEU-CLS dataset) with a MobileNetV2 model exported to ONNX, served through a small FastAPI service.

Classes: crazing, inclusion, patches, pitted_surface, rolled-in_scale, scratches.

## Install

Python 3.12 is recommended.

    cd ai
    py -m pip install -r requirements.txt

## Run the service

    cd ai
    py -m uvicorn service.app:app --port 8000

Check it: open http://localhost:8000/health (should return status ok and classes 6).

## Usage example

    curl.exe http://localhost:8000/health
    curl.exe -X POST -F "file=@crazing_10.jpg" http://localhost:8000/predict
    # response: {"defect": "crazing", "confidence": 0.9999, "latency_ms": 40.97}

You can also test in the browser at http://localhost:8000/docs (POST /predict, Try it out).

## Files

- models/neu_mobilenetv2.onnx : model (float32, 8.49 MB), input 1x3x200x200
- models/classes.json : class names and img_size
- preprocess.py : image preprocessing (size 200, ImageNet mean/std). It must match training exactly.
- service/app.py : the API (GET /health, POST /predict)
- measure_latency.py : latency benchmark

## Results

Model accuracy: 99.26% on a clean test set of 270 images (split 70/15/15, seed 42).

Latency (ONNX Runtime, CPU, random input 1x3x200x200, median of 100 runs after 10 warm-up runs):

| Threads | Median | p95 |
|---|---|---|
| 1 | 20.39 ms | 31.67 ms |
| 4 | 11.92 ms | 16.17 ms |

These numbers are from a Dell laptop CPU, NOT from the Raspberry Pi. They must be re-measured on the Pi:

    py measure_latency.py models/neu_mobilenetv2.onnx 1

## Label-flipping experiment (poisoning)

A fraction of the TRAINING labels was flipped to a random wrong class, the model was retrained with the same settings, and accuracy was measured on the clean test set (270 images).

| Poisoned labels | Last epoch | Best epoch (by clean validation) |
|---|---|---|
| 0% | 99.63% | 99.26% |
| 10% | 99.63% | 99.63% |
| 20% | 99.26% | 100.00% |
| 30% | 99.26% | 99.26% |
| 40% | 98.15% | 94.07% |

Notes: single run (seed 42) on 270 test images, so one image is 0.37% and differences under 1% are noise. Only RANDOM label flipping was tested. Targeted poisoning and backdoor attacks were not tested, so this does not show that the model is safe against poisoning.

## Known limitations

- int8 quantization is not part of this deliverable (it lost accuracy in the first attempt); the model here is float32.
- Latency on the Raspberry Pi is not measured yet.
- Model signing (ML-DSA) is handled by the Security team and is not done here.
