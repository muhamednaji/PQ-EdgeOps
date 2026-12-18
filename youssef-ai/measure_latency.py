"""Measure inference latency of an ONNX model with a random input (no dataset needed).
Usage: python measure_latency.py models/neu_mobilenetv2.onnx [threads]"""
import statistics
import sys
import time

import numpy as np
import onnxruntime as ort

path = sys.argv[1]
threads = int(sys.argv[2]) if len(sys.argv) > 2 else 1
opts = ort.SessionOptions()
opts.intra_op_num_threads = threads
sess = ort.InferenceSession(path, opts, providers=["CPUExecutionProvider"])
inp = sess.get_inputs()[0]
shape = [d if isinstance(d, int) else 1 for d in inp.shape]
x = np.random.rand(*shape).astype(np.float32)

for _ in range(10):                      # warm-up
    sess.run(None, {inp.name: x})
ts = []
for _ in range(100):
    t0 = time.perf_counter()
    sess.run(None, {inp.name: x})
    ts.append((time.perf_counter() - t0) * 1000)
ts.sort()
print(f"{path} | threads={threads} | input={shape}")
print(f"median {statistics.median(ts):.2f} ms | p95 {ts[94]:.2f} ms")
