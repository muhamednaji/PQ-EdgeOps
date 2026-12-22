"""Smoke test for the inference service (works against a container or a local uvicorn).

  python service_smoke_test.py [base_url]        # default http://localhost:8000

It checks GET /health, then sends a generated 200x200 PNG to POST /predict and checks the answer.
Only the Python standard library is needed. The generated image is NOT a real steel image, so the
predicted defect is meaningless; the test only proves that the service answers correctly.
"""
import json
import struct
import sys
import urllib.request
import uuid
import zlib


def make_png(size=200):
    """A grey gradient PNG built by hand (no Pillow needed)."""
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    rows = b"".join(b"\x00" + bytes((x * 255 // (size - 1)) for x in range(size)) for _ in range(size))
    header = struct.pack(">IIBBBBB", size, size, 8, 0, 0, 0, 0)       # 8-bit grayscale
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def multipart(field, filename, content, content_type):
    boundary = uuid.uuid4().hex
    body = (f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{field}"; filename="{filename}"\r\n'
            f"Content-Type: {content_type}\r\n\r\n").encode() + content + f"\r\n--{boundary}--\r\n".encode()
    return body, f"multipart/form-data; boundary={boundary}"


def main():
    base = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000").rstrip("/")

    with urllib.request.urlopen(base + "/health", timeout=10) as r:
        health = json.load(r)
    print("health :", health)
    assert health.get("status") == "ok", "health did not return status ok"

    body, ctype = multipart("file", "test.png", make_png(), "image/png")
    req = urllib.request.Request(base + "/predict", data=body, headers={"Content-Type": ctype})
    with urllib.request.urlopen(req, timeout=30) as r:
        pred = json.load(r)
    print("predict:", pred)
    assert {"defect", "confidence", "latency_ms"} <= set(pred), "missing keys in /predict answer"
    assert 0.0 <= pred["confidence"] <= 1.0
    print("OK: the service works")


if __name__ == "__main__":
    main()
