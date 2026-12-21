# Networking: TLS 1.3 baseline lab

Measures the TLS 1.3 handshake time. This is the baseline we will compare against after adding ML-KEM (hybrid) key exchange.

## Files (network/lab/)

- tls_server.py: simple TLS 1.3 server (127.0.0.1:4433)
- tls_bench.py: client that measures handshake time (1 warm-up + 100 runs)
- cert.pem: self-signed test certificate (lab only, valid 30 days)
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

Terminal 2 (benchmark):

    cd network/lab
    python3 tls_bench.py

For another machine: set HOST to "0.0.0.0" in tls_server.py, copy cert.pem to the client, then run python3 tls_bench.py <server-ip>.

## Results (same machine, loopback)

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

- Loopback numbers are not the final comparison. The real baseline needs two machines or the Raspberry Pi (still to do).
- OpenSSL on the lab laptop: 3.5.5, ML-KEM-512/768/1024 and X25519MLKEM768 are listed. The decision for the Pi is pending.

## Hybrid vs classical TLS 1.3 (localhost, OpenSSL 3.5.5)

| Config | ClientHello (bytes) | key_share (bytes) | handshake median | p95 |
|---|---|---|---|---|
| X25519 | 292 | 32 | 11.62 ms | 14.89 ms |
| X25519MLKEM768 | 1468 | 1216 | 11.75 ms | 13.78 ms |

Method: `network/bench_openssl_cli.py`, 20 warm-up + 300 runs per config, wall time of a full
`openssl s_client` process (includes process start-up, ~10 ms). Evidence: `network/evidence/*.pcap`.
Limits: localhost only (no network latency); the median difference (~0.13 ms) is within noise;
not comparable in absolute terms to the earlier Python `ssl` baseline. Two-device and Pi runs still pending.
