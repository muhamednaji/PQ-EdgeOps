import subprocess, time, statistics, os

CA = os.environ.get("CA_FILE", os.path.expanduser("~/certs/ca.crt"))
CASES = [("X25519", 4434), ("X25519MLKEM768", 4433)]
WARMUP, N = 20, 300

def one(group, port):
    t0 = time.perf_counter()
    r = subprocess.run(
        ["openssl", "s_client", "-connect", f"localhost:{port}", "-tls1_3",
         "-groups", group, "-CAfile", CA, "-verify_hostname", "localhost"],
        input=b"", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    dt = (time.perf_counter() - t0) * 1000
    return dt, r.returncode

for group, port in CASES:
    for _ in range(WARMUP):
        one(group, port)
    times, bad = [], 0
    for _ in range(N):
        dt, rc = one(group, port)
        if rc != 0:
            bad += 1
        times.append(dt)
    times.sort()
    print(f"{group:16s} n={N} failed={bad} "
          f"median={statistics.median(times):.2f} ms "
          f"p95={times[int(0.95*N)-1]:.2f} ms "
          f"min={times[0]:.2f} max={times[-1]:.2f}")
