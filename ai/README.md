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

Latency on a team laptop (Dell CPU, float32, random input 1x3x200x200, median of 100 runs after
10 warm-up runs; the architecture is the same as the committed model):

| Threads | Median | p95 |
|---|---|---|
| 1 | 20.39 ms | 31.67 ms |
| 4 | 11.92 ms | 16.17 ms |

These are laptop numbers, not Raspberry Pi numbers. Re-measure on the Pi with
`python measure_latency.py models/neu_mobilenetv2.onnx 1`.

## Data poisoning experiment (label flipping)

A fraction of the TRAINING labels was flipped to a random wrong class, a new model was trained with
the same settings (seed 42, split 70/15/15), and accuracy was measured on the same clean test set
of 270 images (ai/poisoning_results.csv).

| Poisoned labels | Flipped train images | Test accuracy, last epoch | Test accuracy, best epoch (by clean validation) |
|---|---|---|---|
| 0% | 0 | 99.63% | 99.26% |
| 5% | 63 | 99.26% | 99.63% |
| 10% | 126 | 99.63% | 99.63% |
| 20% | 252 | 99.26% | 100.00% |
| 30% | 378 | 99.26% | 99.26% |
| 40% | 504 | 98.15% | 94.07% |

How to read it:
- Single run on 270 test images: one image is 0.37%, so differences under 1% are noise
  (the 20% row scoring higher than the 0% row is noise, not a benefit of poisoning).
- Accuracy only drops clearly at 40%, and only for the best-epoch model. Random flipping is weak
  poisoning on this easy dataset. Targeted poisoning and backdoors were NOT tested, so this does
  not show that the model is safe.
- These are separate re-trainings made only for the experiment. They are not the models in
  ai/models/, and their weights are not in the repo.

The November plan asked for 0% / 5% / 10%: all three rows exist now (5% was added by Youssef). To repeat or extend the experiment,
run it in Colab (GPU) with the real experiment script, which uses the same settings as the original
training (MobileNetV2 from ImageNet, 200x200, 10 epochs, AdamW lr 5e-4, cosine schedule, split 70/15/15, seed 42):

    # upload the NEU-CLS jpg files to a folder called neu_cls, then:
    python ai/poisoning/poison_experiment.py --data-dir neu_cls --rates 0.05

The script prints the accuracy on the clean test set (last epoch and best epoch) and adds or updates
only the row of that rate in ai/poisoning_results.csv. It never deletes other rows. Only the training
labels are flipped; validation and test labels stay clean. Needs torch, torchvision, scikit-learn and
pillow (already installed in Colab). The flipping and CSV logic is tested in tests/test_ai_poisoning.py.

## Models (ai/models/, copied from the Colab export)
- neu_mobilenetv2.onnx: float32
- neu_mobilenetv2_int8.onnx: static INT8
- classes.json: class names and image size, used by service/app.py

## Files
- preprocess.py: image preprocessing (resize, ImageNet mean/std)
- quantize_int8.py: static INT8 quantization, usage:
  `python quantize_int8.py <images_folder> <out.onnx> [minmax|entropy|percentile] [exclude_last]`
- eval_onnx.py: accuracy of any ONNX model on a folder of TEST images
  (`python eval_onnx.py <test_images_folder> models/neu_mobilenetv2.onnx`)
- measure_latency.py: latency of any ONNX model (`python measure_latency.py models/neu_mobilenetv2.onnx [threads]`)
- poisoning/poison_experiment.py: real label-flipping experiment (train + evaluate), see below
- poisoning_results.csv: results of the label-flipping experiment (see below)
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
