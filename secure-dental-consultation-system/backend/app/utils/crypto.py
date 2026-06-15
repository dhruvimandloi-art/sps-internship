import base64
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from flask import current_app


class CryptoError(Exception):
    pass


def _get_key() -> bytes:
    key_b64 = current_app.config.get("AES_KEY", "")
    if not key_b64:
        raise CryptoError("AES_KEY is not configured")
    try:
        key = base64.urlsafe_b64decode(key_b64)
    except Exception as exc:  # noqa: BLE001
        raise CryptoError("Invalid AES key encoding") from exc
    if len(key) != 32:
        raise CryptoError("AES key must be 32 bytes for AES-256")
    return key


def encrypt_value(value: str | None) -> bytes | None:
    if value is None or value == "":
        return None
    key = _get_key()
    aes = AESGCM(key)
    nonce = os.urandom(12)
    ciphertext = aes.encrypt(nonce, value.encode("utf-8"), None)
    return nonce + ciphertext


def decrypt_value(payload: bytes | None) -> str | None:
    if payload is None:
        return None
    key = _get_key()
    nonce, ciphertext = payload[:12], payload[12:]
    aes = AESGCM(key)
    return aes.decrypt(nonce, ciphertext, None).decode("utf-8")
