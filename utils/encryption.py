from cryptography.fernet import Fernet
import base64


def get_fernet(key_str: str) -> Fernet:
    """Create a Fernet instance from a base64-encoded key string."""
    key_bytes = key_str.encode("utf-8")
    # Pad key if needed (Fernet requires 32 url-safe base64 bytes)
    key_bytes = base64.urlsafe_b64encode(key_bytes.ljust(32)[:32])
    return Fernet(key_bytes)


_fernet = None


def _get_fernet() -> Fernet:
    global _fernet
    if _fernet is None:
        from config import Config
        _fernet = get_fernet(Config.ENCRYPTION_KEY)
    return _fernet


def encrypt_cnic(cnic: str) -> str:
    """Encrypt a CNIC number and return the encrypted string."""
    if not cnic:
        return ""
    f = _get_fernet()
    encrypted = f.encrypt(cnic.encode("utf-8"))
    return encrypted.decode("utf-8")


def decrypt_cnic(encrypted_cnic: str) -> str:
    """Decrypt an encrypted CNIC string back to plaintext."""
    if not encrypted_cnic:
        return ""
    f = _get_fernet()
    decrypted = f.decrypt(encrypted_cnic.encode("utf-8"))
    return decrypted.decode("utf-8")
