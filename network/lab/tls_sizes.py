"""Measure the size of the TLS ClientHello and ServerHello and show which key-exchange group was
really offered and negotiated. It does the same job as the Wireshark filters
`tls.handshake.type == 1` and `== 2`, so the two can be compared.

Run the server first (tls_server.py), then from network/lab:
  python tls_sizes.py [host] [--port 4433]

It sends one connection per mode (classic = X25519 only, default = OpenSSL defaults) through a small
local relay that copies the bytes and records the first handshake messages.
"""
import argparse
import os
import socket
import ssl
import struct
import threading

GROUPS = {
    0x001D: "X25519", 0x0017: "secp256r1", 0x0018: "secp384r1",
    0x0200: "MLKEM512", 0x0201: "MLKEM768", 0x0202: "MLKEM1024",
    0x11EB: "SecP256r1MLKEM768", 0x11EC: "X25519MLKEM768", 0x11ED: "SecP384r1MLKEM1024",
}


def group_name(g):
    return GROUPS.get(g, f"0x{g:04x}")


def parse_hello(data, want):
    """Parse the first TLS record. want=1 for ClientHello, 2 for ServerHello.

    Returns (record_length, handshake_length, [key_share group ids]) or None.
    handshake_length is the same value Wireshark shows in tls.handshake.length.
    """
    if len(data) < 9 or data[0] != 0x16:
        return None
    rec_len = struct.unpack(">H", data[3:5])[0]
    hs = data[5:5 + rec_len]
    if not hs or hs[0] != want:
        return None
    hs_len = int.from_bytes(hs[1:4], "big")
    body = hs[4:4 + hs_len]
    pos = 2 + 32                                   # legacy version + random
    pos += 1 + body[pos]                           # session id
    if want == 1:
        pos += 2 + struct.unpack(">H", body[pos:pos + 2])[0]   # cipher suites
        pos += 1 + body[pos]                       # compression methods
    else:
        pos += 2 + 1                               # chosen cipher suite + compression
    ext_end = pos + 2 + struct.unpack(">H", body[pos:pos + 2])[0]
    pos += 2
    groups = []
    while pos + 4 <= ext_end:
        etype, elen = struct.unpack(">HH", body[pos:pos + 4])
        pos += 4
        ext = body[pos:pos + elen]
        pos += elen
        if etype == 51:                            # key_share
            if want == 1:
                total, p = struct.unpack(">H", ext[:2])[0], 2
                while p < 2 + total:
                    g, klen = struct.unpack(">HH", ext[p:p + 4])
                    groups.append(g)
                    p += 4 + klen
            else:
                groups.append(struct.unpack(">H", ext[:2])[0])
    return rec_len, hs_len, groups


class Relay:
    """Accept ONE connection, forward it to the real server, keep the first bytes of each direction."""

    def __init__(self, host, port):
        self.target = (host, port)
        self.srv = socket.socket()
        self.srv.bind(("127.0.0.1", 0))
        self.srv.listen(1)
        self.port = self.srv.getsockname()[1]
        self.from_client = bytearray()
        self.from_server = bytearray()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _pump(self, src, dst, store):
        try:
            while True:
                chunk = src.recv(65536)
                if not chunk:
                    break
                if len(store) < 20000:
                    store.extend(chunk)
                dst.sendall(chunk)
        except OSError:
            pass
        finally:
            try:
                dst.shutdown(socket.SHUT_WR)
            except OSError:
                pass

    def _run(self):
        client, _ = self.srv.accept()
        server = socket.create_connection(self.target)
        t = threading.Thread(target=self._pump, args=(server, client, self.from_server), daemon=True)
        t.start()
        self._pump(client, server, self.from_client)
        t.join(timeout=5)
        client.close()
        server.close()
        self.srv.close()


def measure(host, port, mode):
    relay = Relay(host, port)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.load_verify_locations(os.environ.get("CA_FILE", "cert.pem"))   # host name check stays ON
    if mode == "classic":
        ctx.set_ecdh_curve("X25519")
    with socket.create_connection(("127.0.0.1", relay.port)) as sock:
        with ctx.wrap_socket(sock, server_hostname="localhost") as tls:
            tls.sendall(b"ping")
            tls.recv(2)
    relay.thread.join(timeout=5)
    return parse_hello(bytes(relay.from_client), 1), parse_hello(bytes(relay.from_server), 2)


def main():
    ap = argparse.ArgumentParser(description="ClientHello / ServerHello sizes")
    ap.add_argument("host", nargs="?", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=4433)
    args = ap.parse_args()
    print(f"OpenSSL (python): {ssl.OPENSSL_VERSION}\n")
    print("| Mode | ClientHello length (bytes) | Groups offered (key_share) | "
          "ServerHello length (bytes) | Group negotiated |")
    print("|---|---|---|---|---|")
    for mode in ("classic", "default"):
        ch, sh = measure(args.host, args.port, mode)
        if not ch or not sh:
            print(f"| {mode} | could not parse | | | |")
            continue
        offered = ", ".join(group_name(g) for g in ch[2])
        chosen = ", ".join(group_name(g) for g in sh[2])
        print(f"| {mode} | {ch[1]} | {offered} | {sh[1]} | {chosen} |")
    print("\nLengths are the handshake message length (Wireshark: tls.handshake.length).")


if __name__ == "__main__":
    main()
