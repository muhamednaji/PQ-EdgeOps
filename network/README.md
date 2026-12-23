# Networking: TLS 1.3 baseline lab

Measures the TLS 1.3 handshake time. This is the baseline we will compare against after adding ML-KEM (hybrid) key exchange.

## Files (network/lab/)

- tls_server.py: simple TLS 1.3 server (127.0.0.1:4433)
- tls_bench.py: client that measures handshake time (1 warm-up + 100 runs). Options: `--mode classic|default`, `--runs`, `--out`, `--port`, host
- tls_sizes.py: measures ClientHello / ServerHello size and shows which key-exchange group was negotiated (same numbers as Wireshark)
- ../collect_openssl_info.sh: collects OS / OpenSSL / ML-KEM facts of a device (guide step 3)
- cert.pem: self-signed test certificate (lab only), CN=localhost with SAN localhost / 127.0.0.1, valid until 2027-12-22. Its private key is only on Abdulrahman's laptop, so every other machine generates its own pair (see Setup) and must never commit its cert.pem
- ../bench_openssl_cli.py: benchmark with the `openssl s_client` command line (needs OpenSSL 3.5+ and two `openssl s_server` instances)
- ../evidence/: small packet captures (classic.pcap, hybrid.pcap) that prove the ClientHello / ServerHello sizes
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

## Hybrid vs classical TLS 1.3 (localhost, OpenSSL 3.5.5)

| Config | ClientHello frame (bytes) | key_share (bytes) | handshake median | p95 |
|---|---|---|---|---|
| X25519 | 292 | 32 | 11.62 ms | 14.89 ms |
| X25519MLKEM768 | 1468 | 1216 | 11.75 ms | 13.78 ms |

The ClientHello column is the whole Ethernet frame length (Ethernet + IP + TCP + TLS), not the handshake message
length. Measured from `network/evidence/*.pcap` with `network/lab/tls_sizes.py`, the handshake message lengths
(the Wireshark `tls.handshake.length` value) are: classic ClientHello 217 B and ServerHello 118 B; hybrid
ClientHello 1393 B and ServerHello 1206 B.

Method: `network/bench_openssl_cli.py`, 20 warm-up + 300 runs per config, wall time of a full
`openssl s_client` process (includes process start-up, ~10 ms). Evidence: `network/evidence/*.pcap`.
Limits: localhost only (no network latency); the median difference (~0.13 ms) is within noise;
not comparable in absolute terms to the earlier Python `ssl` baseline. Two-device and Pi runs still pending.
TODO (Abdulrahman): add the exact `openssl s_server` commands (ports 4433 hybrid and 4434 classic) and how the
CA in `~/certs/ca.crt` was created, so that anyone can repeat this run. The CA path can be set with `CA_FILE`.

## Python tls_bench: classical vs hybrid (localhost, OpenSSL 3.5.5)

Python on OpenSSL 3.5.x offers X25519MLKEM768 by default (ClientHello 1544 B, server replies with a
1120 B key share). Classical is pinned with `ECDH_CURVE=X25519` (ClientHello 310 B, 32 B key share).
Run with `CA_FILE=/path/to/ca.crt` (certificate must carry a SAN; hostname check is enforced).

| Config | handshake median (9 paired runs) | range |
|---|---|---|
| X25519 | 2.38 ms | 2.28 - 2.50 |
| X25519MLKEM768 | 2.81 ms | 2.71 - 2.95 |

Hybrid was slower in all 9 pairs (about +0.43 ms, 0.34 - 0.55). The raw per-run files of these 9 pairs are not in
the repo; save new runs with `--out` so the numbers can be checked (Hazem's runs are in `network/lab/tls_classic.csv`
and `tls_default.csv`, see docs/network-decision.md). Limits: localhost only, one machine,
100 handshakes per run, sequential clients; the extra network cost (ClientHello above the 1500 B MTU)
is not measured yet. The earlier 1.977 ms baseline is not comparable (different machine, hostname
check disabled, unknown key-exchange group).
