# PQ-EdgeOps - Security (pqc_core v0.1)

Post-quantum cryptography library used by the other teams:
- **ML-KEM-768 (FIPS 203)**: key exchange, `pqc_core/kem.py`
- **ML-DSA-65 (FIPS 204)**: digital signatures, `pqc_core/sig.py`

Both are built on liboqs (C) through the `liboqs-python` wrapper (`import oqs`).

## Install

Windows: work inside WSL (Ubuntu), the build is much easier there.

    sudo apt update
    sudo apt install -y git cmake ninja-build build-essential libssl-dev python3-venv python3-pip
    cd PQ-EdgeOps/security
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt

The first `import oqs` downloads and builds liboqs by itself. It takes a few minutes, once.

Check: `python -c "import oqs; print('ML-KEM-768' in oqs.get_enabled_kem_mechanisms(), 'ML-DSA-65' in oqs.get_enabled_sig_mechanisms())"` must print `True True`.

## Usage

Run from the `security` folder (or add it to `PYTHONPATH`).

    from pqc_core.kem import kem_keygen, kem_encaps, kem_decaps
    from pqc_core.sig import sig_keygen, sign, verify

    pub, sec = kem_keygen()                    # server
    ct, secret_device = kem_encaps(pub)        # device: ciphertext + shared secret
    assert kem_decaps(sec, ct) == secret_device  # server gets the same secret

    spub, ssec = sig_keygen()
    sig = sign(ssec, b"model-v1")
    assert verify(spub, b"model-v1", sig) is True and verify(spub, b"model-v2", sig) is False

## Tests

    cd security
    python -m pytest -v

6 tests must pass (KEM secret match, tampered ciphertext, valid signature, modified message,
wrong key, and the standard key/signature sizes). On a machine without liboqs the tests are
skipped; in CI liboqs is installed, so they always run there.

## Benchmark

    cd security
    PYTHONPATH=. python bench.py      # writes bench_results.csv

Median of 100 runs, run on a team laptop (NOT on the Raspberry Pi, to be repeated there):

| Operation | Median (ms) |
|---|---|
| ML-KEM-768 keygen | 0.025 |
| ML-KEM-768 encaps | 0.026 |
| ML-KEM-768 decaps | 0.028 |
| ML-DSA-65 keygen | 0.057 |
| ML-DSA-65 sign (1 KB message) | 0.117 |
| ML-DSA-65 verify (1 KB message) | 0.055 |

| Item | Size (bytes) |
|---|---|
| ML-KEM-768 public key | 1184 |
| ML-KEM-768 ciphertext | 1088 |
| ML-DSA-65 public key | 1952 |
| ML-DSA-65 signature | 3309 |

The sizes are what makes PQC hard on weak devices: the signature is 3309 bytes and the KEM public
key (1184 bytes) travels inside the TLS ClientHello.

## Authors

Mohamed Farag (ML-KEM), Mahmoud Heshmat (ML-DSA).
