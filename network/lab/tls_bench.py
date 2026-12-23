"""Measure the TLS 1.3 handshake time. Run the server first (tls_server.py), then:

  python tls_bench.py [host] [--port 4433] [--mode default|classic] [--runs 100] [--out file.csv]
                      [--ca cert.pem] [--server-name localhost]

mode default : OpenSSL defaults. With OpenSSL 3.5 or newer this already offers the hybrid group
               X25519MLKEM768, so the result can be a HYBRID handshake.
mode classic : the client offers only X25519 (no post-quantum). This is the classical baseline.
Environment variables (optional): ECDH_CURVE pins any group by name (overrides --mode),
CA_FILE is the certificate to trust (same as --ca).

The certificate must carry a subjectAltName for the server name (the setup command in
network/README.md creates one): the host name check is enforced.
Use tls_sizes.py to PROVE which group was really negotiated before you trust a result.
"""
import argparse
import csv
import os
import socket
import ssl
import statistics
import time


def make_context(mode, ca_file, curve=None):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.load_verify_locations(ca_file)           # host name check stays ON (PROTOCOL_TLS_CLIENT default)
    curve = curve or ("X25519" if mode == "classic" else None)
    if curve:
        ctx.set_ecdh_curve(curve)
    return ctx


def one_handshake(ctx, host, port, server_name):
    t0 = time.perf_counter()
    with socket.create_connection((host, port)) as sock:
        with ctx.wrap_socket(sock, server_hostname=server_name) as tls:
            ms = (time.perf_counter() - t0) * 1000
            tls.sendall(b"ping")
            tls.recv(2)
            return ms, tls.version(), tls.cipher()[0]


def main():
    ap = argparse.ArgumentParser(description="TLS 1.3 handshake benchmark")
    ap.add_argument("host", nargs="?", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=4433)
    ap.add_argument("--mode", choices=["default", "classic"], default="default")
    ap.add_argument("--runs", type=int, default=100)
    ap.add_argument("--out", default=None, help="CSV file name (default: tls_<mode>.csv)")
    ap.add_argument("--ca", default=os.environ.get("CA_FILE", "cert.pem"))
    ap.add_argument("--server-name", default="localhost")
    args = ap.parse_args()
    out = args.out or f"tls_{args.mode}.csv"

    ctx = make_context(args.mode, args.ca, os.environ.get("ECDH_CURVE"))
    one_handshake(ctx, args.host, args.port, args.server_name)   # warm-up: first connection is slower, discard it
    times = []
    version = cipher = None
    for _ in range(args.runs):
        ms, version, cipher = one_handshake(ctx, args.host, args.port, args.server_name)
        times.append(ms)

    s = sorted(times)
    print(f"OpenSSL (python) : {ssl.OPENSSL_VERSION}")
    print(f"mode        : {args.mode}" + (f" (ECDH_CURVE={os.environ['ECDH_CURVE']})" if os.environ.get("ECDH_CURVE") else ""))
    print(f"TLS version : {version}")
    print(f"cipher      : {cipher}")
    print(f"handshakes  : {args.runs} (after 1 warm-up)")
    print(f"median (ms) : {statistics.median(times):.3f}")
    print(f"p95 (ms)    : {s[max(int(0.95 * args.runs) - 1, 0)]:.3f}")
    print(f"max (ms)    : {max(times):.3f}")
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["run", "handshake_ms"])
        for i, t in enumerate(times, 1):
            w.writerow([i, f"{t:.3f}"])
    print(f"saved {out}")


if __name__ == "__main__":
    main()
