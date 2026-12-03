"""Log the model-comparison results we already measured (per Ahmed Talal's compression_results.csv on feat/ai) into MLflow.
Run from the ai folder, with MLflow running:  python log_existing_results.py
Optionally put the .onnx files in ai/models/ and they are uploaded as artifacts."""
import pathlib
import mlflow

mlflow.set_tracking_uri("http://localhost:5000")
mlflow.set_experiment("neu-cls-compression")

RESULTS = [
    # name, file, size_mb, test_accuracy_pct, latency_ms (per Ahmed Talal's compression_results.csv on feat/ai)
    ("resnet18-fp32", "neu_resnet18.onnx", 42.64, 99.63, 47.86),
    ("mobilenetv2-fp32", "neu_mobilenetv2.onnx", 8.49, 100.0, 9.19),
    ("mobilenetv2-int8-v1", "neu_mobilenetv2_int8.onnx", 2.49, 94.81, 7.33),
]

for name, fname, size_mb, acc, ms in RESULTS:
    with mlflow.start_run(run_name=name):
        mlflow.log_param("file", fname)
        mlflow.log_param("environment", "Colab, 1 thread")
        mlflow.log_metric("size_mb", size_mb)
        mlflow.log_metric("test_accuracy_pct", acc)
        mlflow.log_metric("latency_ms", ms)
        p = pathlib.Path("models") / fname
        if p.exists():
            mlflow.log_artifact(str(p))
            print("uploaded", p)
        print("logged", name)
print("Open http://localhost:5000 -> neu-cls-compression")
