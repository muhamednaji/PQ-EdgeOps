# Network decision: OpenSSL 3.5 or application-level channel

Status: DRAFT (Raspberry Pi version still unknown)

## OpenSSL version per device

| Device | OS | OpenSSL | ML-KEM listed |
|---|---|---|---|
| Abdulrahman laptop (WSL) | Ubuntu (resolute) | 3.5.5 | Yes: ML-KEM-512/768/1024, X25519MLKEM768 |
| Hazem laptop | TBD | TBD | TBD |
| Raspberry Pi | TBD | TBD | TBD |

## Handshake message sizes (Wireshark, loopback, TLS 1.3 baseline)

Capture on the loopback interface while `tls_bench.py` runs. Display filters:
`tls.handshake.type == 1` (ClientHello) and `tls.handshake.type == 2` (ServerHello).

| Message | Length (bytes) | Measured by |
|---|---|---|
| ClientHello | TBD | Hazem |
| ServerHello | TBD | Hazem |
| Handshake time (median, from network/lab/tls_baseline.csv) | 1.977 ms | Abdulrahman |

After the hybrid group X25519MLKEM768 is added, the ClientHello should grow by about 1184 bytes
(the ML-KEM-768 public key). Repeat the capture then and compare.

## Decision (provisional)

Use OpenSSL 3.5 with the hybrid group X25519MLKEM768 in TLS 1.3. It is already available on the lab laptop with no extra install. The final decision depends on the Raspberry Pi, because its OpenSSL version comes with its OS.

## Fallback

If the Pi has OpenSSL older than 3.5 and cannot be upgraded: build an application-level channel using pqc_core (ML-KEM-768, from the Security team) and encrypt the data with AES-GCM.

## Why hybrid

X25519 is proven but breakable by a future quantum computer. ML-KEM resists quantum attacks but is new. Combining both keeps the connection secure as long as either one holds.
