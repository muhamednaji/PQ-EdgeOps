"""Tests for network/lab/tls_sizes.py (no server, no certificate needed)."""
import pathlib
import ssl
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "network" / "lab"))
import tls_sizes  # noqa: E402


def client_hello(classic):
    """Return the raw ClientHello bytes that Python's ssl module would send."""
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    if classic:
        ctx.set_ecdh_curve("X25519")
    incoming, outgoing = ssl.MemoryBIO(), ssl.MemoryBIO()
    tls = ctx.wrap_bio(incoming, outgoing, server_hostname="localhost")
    with pytest.raises(ssl.SSLWantReadError):
        tls.do_handshake()
    return outgoing.read()


def test_classic_client_hello_offers_only_x25519():
    rec_len, hs_len, groups = tls_sizes.parse_hello(client_hello(True), 1)
    assert groups == [0x001D]
    assert hs_len == rec_len - 4            # one handshake message in one record


@pytest.mark.skipif(ssl.OPENSSL_VERSION_INFO < (3, 5), reason="hybrid group needs OpenSSL 3.5+")
def test_default_client_hello_is_hybrid_and_much_bigger_on_openssl_35():
    classic = tls_sizes.parse_hello(client_hello(True), 1)
    default = tls_sizes.parse_hello(client_hello(False), 1)
    assert 0x11EC in default[2]             # X25519MLKEM768
    assert default[1] - classic[1] > 1000   # the ML-KEM-768 public key is 1184 bytes


def test_garbage_and_wrong_type_return_none():
    assert tls_sizes.parse_hello(b"not tls at all", 1) is None
    assert tls_sizes.parse_hello(client_hello(True), 2) is None   # it is a ClientHello, not a ServerHello


def test_group_names():
    assert tls_sizes.group_name(0x11EC) == "X25519MLKEM768"
    assert tls_sizes.group_name(0x001D) == "X25519"
    assert tls_sizes.group_name(0x9999) == "0x9999"
