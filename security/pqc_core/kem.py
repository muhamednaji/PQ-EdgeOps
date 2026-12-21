"""ML-KEM-768 (FIPS 203): key exchange."""
import oqs

KEM_ALG = "ML-KEM-768"

def kem_keygen():
    """Server side: returns (public_key, secret_key)."""
    with oqs.KeyEncapsulation(KEM_ALG) as kem:
        return kem.generate_keypair(), kem.export_secret_key()

def kem_encaps(public_key):
    """Device side: returns (ciphertext, shared_secret)."""
    with oqs.KeyEncapsulation(KEM_ALG) as kem:
        return kem.encap_secret(public_key)

def kem_decaps(secret_key, ciphertext):
    """Server side: returns the same shared secret."""
    with oqs.KeyEncapsulation(KEM_ALG, secret_key) as kem:
        return kem.decap_secret(ciphertext)
