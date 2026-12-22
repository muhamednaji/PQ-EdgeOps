# Network decision: OpenSSL 3.5 or application-level channel

Status: PROVISIONAL. OpenSSL 3.5 or newer with the hybrid group X25519MLKEM768 works on the
laptops tested. The Raspberry Pi has not been measured yet (device not available), so this decision
is not final.

## OpenSSL version per device (guide step 3)

| Device | OS | Arch | OpenSSL | ML-KEM / hybrid group listed |
|---|---|---|---|---|
| Abdulrahman laptop (WSL) | Ubuntu (resolute) | not recorded | 3.5.5 | Yes: ML-KEM-512/768/1024, X25519MLKEM768 |
| Hazem laptop (Kali VM) | Kali GNU/Linux Rolling | x86_64 (VM) | 3.6.5 | Yes: ML-KEM-512/768/1024, X25519MLKEM768, X448MLKEM1024, SecP256r1MLKEM768, SecP384r1MLKEM1024 |
| Hazem laptop (Windows) | Windows | not recorded | 4.1.0 (Git for Windows CLI); 3.5.10 (Python ssl) | Yes: ML-KEM-512/768/1024, X25519MLKEM768, X448MLKEM1024, SecP256r1MLKEM768, SecP384r1MLKEM1024 |
| Raspberry Pi | TBD | aarch64 (expected) | TBD | TBD |

Source of the Hazem Kali row: the terminal output he reported (`openssl version`, `openssl list -kem-algorithms`,
`openssl list -tls-groups`). The Pi row stays TBD until the device is available. An x86_64 machine is
not a Raspberry Pi and must not be recorded as one.

To fill a row, run `bash network/collect_openssl_info.sh` on the device and paste the facts here.
Remember that the OpenSSL version on the Pi comes with its OS, so also record the Pi OS and
`apt policy openssl`.

## Hybrid TLS 1.3 test (reproducible)

Hazem reported a successful TLS 1.3 connection on his Kali VM: negotiated group `X25519MLKEM768`,
TLS 1.3, cipher `TLS_AES_256_GCM_SHA384`. To make it reproducible, keep the commands next to the result:

    openssl s_server -accept 4433 -cert cert.pem -key key.pem -tls1_3 -groups X25519MLKEM768
    openssl s_client -connect 127.0.0.1:4433 -tls1_3 -groups X25519MLKEM768
    # the output must contain: Negotiated TLS1.3 group: X25519MLKEM768

TODO (Hazem): paste the commands you really ran on Kali and the line that shows the negotiated group.

Windows run (PowerShell, in `network/lab`, Python 3.14.11 with OpenSSL 3.5.10):

    python tls_server.py                  # window 1
    python tls_sizes.py                   # window 2
    python tls_bench.py --mode classic
    python tls_bench.py --mode default

`tls_sizes.py` reported that the default mode negotiated `X25519MLKEM768`. The benchmark used TLS 1.3
with cipher `TLS_AES_256_GCM_SHA384`.

## Handshake message sizes (guide step 4)

Measured on loopback with `python network/lab/tls_sizes.py` (server running). The filters for a Wireshark
cross-check are `tls.handshake.type == 1` (ClientHello) and `tls.handshake.type == 2` (ServerHello),
column "Length" of the handshake message (`tls.handshake.length`). The Windows numbers below have
not been cross-checked in Wireshark.

| Mode | ClientHello (bytes) | ServerHello (bytes) | Group negotiated | Measured by |
|---|---|---|---|---|
| classic (X25519 only) | 226 | 118 | X25519 | Hazem (Windows) |
| default (OpenSSL defaults) | 1460 | 1206 | X25519MLKEM768 | Hazem (Windows) |

What to expect: the ML-KEM-768 public key (1184 bytes) goes in the ClientHello and the ciphertext
(1088 bytes) goes in the ServerHello, so a hybrid handshake is about 1.2 KB larger in the ClientHello
and about 1.1 KB larger in the ServerHello than a classical X25519 handshake.

## Handshake time

| Run | Device | Python OpenSSL | Mode | Median (ms) | p95 (ms) | File |
|---|---|---|---|---|---|---|
| Original baseline | Abdulrahman laptop | 3.5.5 (system) | not recorded, see warning | 1.977 | 2.324 | network/lab/tls_baseline.csv |
| Loopback, 100 handshakes | Hazem laptop (Windows) | 3.5.10 | classic | 2.000 | 2.118 | network/lab/tls_classic.csv |
| Loopback, 100 handshakes | Hazem laptop (Windows) | 3.5.10 | default | 2.215 | 2.442 | network/lab/tls_default.csv |

Warning: with OpenSSL 3.5 or newer, Python's default TLS settings already offer X25519MLKEM768 and the
server accepts it. So the original `tls_baseline.csv` (made on OpenSSL 3.5.5 without restricting the group)
may be a HYBRID measurement and not a classical baseline. Check it with `tls_sizes.py` on that machine:
if the default mode negotiates X25519MLKEM768, the real classical baseline is the `classic` mode run.

Keep results from different machines and different modes in separate, clearly named CSV files.
Do not mix them in one table.

## Decision (provisional)

Use OpenSSL TLS 1.3 with the hybrid group `X25519MLKEM768` when the target device has OpenSSL 3.5
or newer and lists that group. Both laptops tested meet this.

Final decision for the Raspberry Pi: pending. It depends on the OpenSSL version of the Pi OS and on
measurements on the real device (aarch64).

## Fallback

If the Pi has OpenSSL older than 3.5 and cannot be upgraded: build an application-level channel using
pqc_core (ML-KEM-768, from the Security team, now in `security/`) and encrypt the data with AES-GCM.

## Why hybrid

X25519 is proven but breakable by a future quantum computer. ML-KEM resists quantum attacks but is new.
Combining both keeps the connection secure as long as either one holds.
