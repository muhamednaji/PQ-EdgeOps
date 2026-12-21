import csv, statistics, time
from pqc_core.kem import kem_keygen, kem_encaps, kem_decaps
from pqc_core.sig import sig_keygen, sign, verify

N = 100
MSG = b"x" * 1024

def timeit(fn):
    ts = []
    for _ in range(N):
        t0 = time.perf_counter()
        fn()
        ts.append((time.perf_counter() - t0) * 1000)
    return statistics.median(ts)

kpub, ksec = kem_keygen()
ct, _ = kem_encaps(kpub)
spub, ssec = sig_keygen()
sig = sign(ssec, MSG)

rows = [
    ("ML-KEM-768 keygen", timeit(kem_keygen)),
    ("ML-KEM-768 encaps", timeit(lambda: kem_encaps(kpub))),
    ("ML-KEM-768 decaps", timeit(lambda: kem_decaps(ksec, ct))),
    ("ML-DSA-65 keygen", timeit(sig_keygen)),
    ("ML-DSA-65 sign", timeit(lambda: sign(ssec, MSG))),
    ("ML-DSA-65 verify", timeit(lambda: verify(spub, MSG, sig))),
]

sizes = [
    ("KEM public key", len(kpub)),
    ("DSA public key", len(spub)),
    ("KEM ciphertext", len(ct)),
    ("DSA signature", len(sig)),
]

with open("bench_results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["operation", "median_ms"])
    for name, ms in rows:
        w.writerow([name, f"{ms:.3f}"])
    w.writerow([])
    w.writerow(["item", "bytes"])
    for name, b in sizes:
        w.writerow([name, b])

for name, ms in rows:
    print(f"{name:22s} {ms:8.3f} ms")
for name, b in sizes:
    print(f"{name:22s} {b:8d} bytes")
