# Inference service image. Build context = the ai/ folder:
#   docker build -t pq-edgeops-ai ai
#   docker run --rm -p 8000:8000 pq-edgeops-ai
# Works on x86 and on Raspberry Pi 4 (arm64): python:3.11-slim and onnxruntime have arm64 builds.
FROM python:3.11-slim
WORKDIR /app
COPY service/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY service/app.py /app/service/app.py
COPY models/neu_mobilenetv2_int8.onnx models/classes.json /app/models/
ENV MODEL_PATH=models/neu_mobilenetv2_int8.onnx \
    CLASSES_PATH=models/classes.json
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "service.app:app", "--host", "0.0.0.0", "--port", "8000"]
