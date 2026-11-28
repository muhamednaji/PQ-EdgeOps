# Network decision: OpenSSL 3.5 or application-level channel

Status: DRAFT (Raspberry Pi version still unknown)

## OpenSSL version per device

| Device | OS | OpenSSL | ML-KEM listed |
|---|---|---|---|
| Abdulrahman laptop (WSL) | Ubuntu (resolute) | 3.5.5 | Yes: ML-KEM-512/768/1024, X25519MLKEM768 |
| Hazem laptop | TBD | TBD | TBD |
| Raspberry Pi | TBD | TBD | TBD |

## Decision (provisional)

Use OpenSSL 3.5 with the hybrid group X25519MLKEM768 in TLS 1.3. It is already available on the lab laptop with no extra install. The final decision depends on the Raspberry Pi, because its OpenSSL version comes with its OS.

## Fallback

If the Pi has OpenSSL older than 3.5 and cannot be upgraded: build an application-level channel using core_pqc (ML-KEM-768, from the Security team) and encrypt the data with AES-GCM.

## Why hybrid

X25519 is proven but breakable by a future quantum computer. ML-KEM resists quantum attacks but is new. Combining both keeps the connection secure as long as either one holds.
