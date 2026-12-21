from pqc_core.kem import kem_keygen, kem_encaps, kem_decaps
from pqc_core.sig import sig_keygen, sign, verify

def test_kem_shared_secret_matches():
    pub, sec = kem_keygen()
    ct, ss_device = kem_encaps(pub)
    assert kem_decaps(sec, ct) == ss_device

def test_kem_tampered_ciphertext_gives_different_secret():
    pub, sec = kem_keygen()
    ct, ss_device = kem_encaps(pub)
    bad = bytearray(ct)
    bad[0] ^= 1
    assert kem_decaps(sec, bytes(bad)) != ss_device

def test_signature_valid():
    pub, sec = sig_keygen()
    msg = b"model-v1"
    assert verify(pub, msg, sign(sec, msg)) is True

def test_signature_rejects_modified_message():
    pub, sec = sig_keygen()
    s = sign(sec, b"model-v1")
    assert verify(pub, b"model-v2", s) is False

def test_sizes_match_the_standards():
    # FIPS 203 (ML-KEM-768) and FIPS 204 (ML-DSA-65) fixed sizes, in bytes
    kpub, _ = kem_keygen()
    ct, _ = kem_encaps(kpub)
    spub, ssec = sig_keygen()
    assert (len(kpub), len(ct)) == (1184, 1088)
    assert (len(spub), len(sign(ssec, b"x"))) == (1952, 3309)


def test_signature_rejects_wrong_key():
    pub1, sec1 = sig_keygen()
    pub2, _ = sig_keygen()
    s = sign(sec1, b"model-v1")
    assert verify(pub2, b"model-v1", s) is False
