# Networking: TLS 1.3 baseline lab

Measures the TLS 1.3 handshake time. This is the baseline we will compare against after adding ML-KEM (hybrid) key exchange.

## Files (network/lab/)

- tls_server.py: simple TLS 1.3 server (127.0.0.1:4433)
- tls_bench.py: client that measures handshake time (1 warm-up + 100 runs). Options: `--mode classic|default`, `--runs`, `--out`, `--port`, host
- tls_sizes.py: measures ClientHello / ServerHello size and shows which key-exchange group was negotiated (same numbers as Wireshark)
- ../collect_openssl_info.sh: collects OS / OpenSSL / ML-KEM facts of a device (guide step 3)
- cert.pem: self-signed test certificate (lab only, valid 30 days: this one expires on 2026-12-28, then regenerate it with the command below and copy the new cert.pem to every client)
- tls_baseline.csv: raw handshake times in ms
- .gitignore: keeps key.pem out of git

## Setup

key.pem (private key) is NOT in the repo. Generate your own pair inside network/lab:

    openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes \
      -keyout key.pem -out cert.pem -days 30 -subj "/CN=localhost" \
      -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"

## Run

Terminal 1 (server):

    cd network/lab
    python3 tls_server.py

Terminal 2 (benchmark, one run per mode, results go to separate CSV files):

    cd network/lab
    python3 tls_bench.py --mode classic    # X25519 only (no post-quantum)    -> tls_classic.csv
    python3 tls_bench.py --mode default    # OpenSSL defaults (hybrid with OpenSSL 3.5+) -> tls_default.csv
    python3 tls_sizes.py                   # ClientHello / ServerHello sizes and negotiated group

IMPORTANT: with OpenSSL 3.5 or newer the default mode is already hybrid (X25519MLKEM768). Always run
`tls_sizes.py` to see what was really negotiated before calling a result "classical" or "hybrid".

For another machine: set HOST to "0.0.0.0" in tls_server.py, copy cert.pem to the client, then run python3 tls_bench.py <server-ip>.

## Results of the original run (Abdulrahman, same machine, loopback)

| Item | Value |
|---|---|
| TLS version | TLSv1.3 |
| Cipher | TLS_AES_256_GCM_SHA384 |
| Handshakes | 100 (after 1 warm-up, first run discarded) |
| Median | 1.977 ms |
| p95 | 2.324 ms |
| Max | 2.623 ms |

The first handshake is slower (one earlier run measured 14.188 ms), so it is discarded as warm-up.

## Notes

- This run did not restrict the key-exchange group. On OpenSSL 3.5.5 it may therefore be a hybrid handshake, not a classical baseline (see docs/network-decision.md).
- Loopback numbers are not the final comparison. The real baseline needs two machines or the Raspberry Pi (still to do).
- OpenSSL on the lab laptop: 3.5.5, ML-KEM-512/768/1024 and X25519MLKEM768 are listed. The decision for the Pi is pending.
