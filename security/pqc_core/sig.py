"""ML-DSA-65 (FIPS 204): digital signatures."""
import oqs

SIG_ALG = "ML-DSA-65"

def sig_keygen():
    """Returns (public_key, secret_key)."""
    with oqs.Signature(SIG_ALG) as sig:
        return sig.generate_keypair(), sig.export_secret_key()

def sign(secret_key, message: bytes) -> bytes:
    with oqs.Signature(SIG_ALG, secret_key) as sig:
        return sig.sign(message)

def verify(public_key, message: bytes, signature: bytes) -> bool:
    with oqs.Signature(SIG_ALG) as sig:
        return sig.verify(message, signature, public_key)
