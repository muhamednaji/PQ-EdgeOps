# AI: NEU-CLS steel-surface defect classification

## Data and model
- Dataset: NEU-CLS, 6 defect classes (crazing, inclusion, patches, pitted_surface,
  rolled-in_scale, scratches), 1800 images.
- Model: MobileNetV2 (transfer learning from ImageNet), exported to ONNX.
  The class names are read from the file name (for example `patches_185.jpg`).

## Results (ai/compression_results.csv)
| Model | Size | Test accuracy | Median latency |
|---|---|---|---|
| ResNet18 (float32) | 42.64 MB | 99.63% | 47.86 ms |
| MobileNetV2 (float32) | 8.49 MB | 100% | 9.19 ms |
| MobileNetV2 (int8, static) | 2.49 MB | 94.81% | 7.33 ms |

Latency was measured on a Colab CPU, not on the Raspberry Pi 4.
The int8 model is about 3.4x smaller than the float32 one and loses about 5 points
of accuracy. Improving this (other calibration methods, more calibration images,
excluding sensitive layers) is planned for later in the project.

## Models (ai/models/, copied from the Colab export)
- neu_mobilenetv2.onnx: float32
- neu_mobilenetv2_int8.onnx: static INT8
- classes.json: class names and image size, used by service/app.py

## Files
- preprocess.py: image preprocessing (resize, ImageNet mean/std)
- quantize_int8.py: static INT8 quantization, usage:
  `python quantize_int8.py <images_folder> <out.onnx> [minmax|entropy|percentile] [exclude_last]`
- measure_latency.py: latency of any ONNX model (`python measure_latency.py models/neu_mobilenetv2.onnx [threads]`)
- log_existing_results.py: logs the results above to MLflow
- service/app.py: FastAPI inference service (`GET /health`, `POST /predict`)
- compression_results_v2_dynamic_int8.csv: an earlier v2 experiment with dynamic
  quantization; its int8 model was slower than float32 (143 ms vs 8.45 ms) and was dropped.

## Install and run
    pip install -r requirements.txt
    cd ai
    set MODEL_PATH=models/neu_mobilenetv2_int8.onnx   (PowerShell: $env:MODEL_PATH="models/neu_mobilenetv2_int8.onnx")
    python -m uvicorn service.app:app --port 8000

## Docker
    docker build -t pq-edgeops-ai ai
    docker run --rm -p 8000:8000 pq-edgeops-ai
Then open http://localhost:8000/health and http://localhost:8000/docs.
The image contains only the INT8 model and classes.json (the float32 model is excluded).

## Tests
    pip install pytest numpy pillow onnxruntime fastapi httpx python-multipart
    pytest -q tests

## Poisoning & Accuracy Notes
- Test accuracy of **99.26%** on NEU-CLS refers to the **best epoch** checkpoint, not the final epoch.
- Label-flipping (poisoning) experiments use seed=42 with i/poisoning/poison_experiment.py and are tracked in i/poisoning_results.csv:

| Poison Rate | Seed | Model | Split | Accuracy (%) | Status |
| :--- | :---: | :--- | :---: | :---: | :--- |
| 0% | 42 | MobileNetV2 | test | - | Baseline reference from PR #9 |
| 5% | 42 | MobileNetV2 | test | - | Pending Colab run (update after execution) |
| 10% | 42 | MobileNetV2 | test | - | Reference from PR #9 |
