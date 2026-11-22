import os
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.conf import settings

def _get_aes_key() -> bytes:
    raw_key = getattr(settings, 'ENCRYPTION_KEY', '') or 'dGhpc2lzYTMydnl0ZWtleWZvcmFlc2VuY3J5cHRpb24xMjM='
    try:
        decoded = base64.b64decode(raw_key)
        if len(decoded) == 32:
            return decoded
    except Exception:
        pass
    # Derive fixed 32 bytes from raw key if not valid base64 32 bytes
    return raw_key.encode('utf-8').ljust(32, b'0')[:32]

def encrypt_secret(plaintext: str) -> str:
    """Encrypts plaintext string using AES-GCM and returns base64 string with nonce."""
    if not plaintext:
        return ''
    key = _get_aes_key()
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode('utf-8'), None)
    combined = nonce + ciphertext
    return base64.b64encode(combined).decode('utf-8')

def decrypt_secret(encrypted_b64: str) -> str:
    """Decrypts base64 encoded AES-GCM ciphertext."""
    if not encrypted_b64:
        return ''
    try:
        combined = base64.b64decode(encrypted_b64.encode('utf-8'))
        nonce = combined[:12]
        ciphertext = combined[12:]
        key = _get_aes_key()
        aesgcm = AESGCM(key)
        decrypted = aesgcm.decrypt(nonce, ciphertext, None)
        return decrypted.decode('utf-8')
    except Exception:
        return ''
