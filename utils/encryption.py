import os
import base64
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from config import ENCRYPTION_KEY_FILE, DB_ENCRYPTION_ENABLED


class EncryptionUtil:
    _instance = None
    _fernet = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        if not DB_ENCRYPTION_ENABLED:
            return

        key_file = Path(ENCRYPTION_KEY_FILE)
        if key_file.exists():
            with open(key_file, "rb") as f:
                key = f.read()
        else:
            key = Fernet.generate_key()
            key_file.parent.mkdir(parents=True, exist_ok=True)
            with open(key_file, "wb") as f:
                f.write(key)
            try:
                import stat
                os.chmod(key_file, stat.S_IRUSR | stat.S_IWUSR)
            except:
                pass

        self._fernet = Fernet(key)

    def encrypt(self, data: str) -> str:
        if not DB_ENCRYPTION_ENABLED or data is None:
            return data
        try:
            encrypted = self._fernet.encrypt(data.encode("utf-8"))
            return base64.b64encode(encrypted).decode("utf-8")
        except Exception:
            return data

    def decrypt(self, encrypted_data: str) -> str:
        if not DB_ENCRYPTION_ENABLED or encrypted_data is None:
            return encrypted_data
        try:
            decoded = base64.b64decode(encrypted_data.encode("utf-8"))
            decrypted = self._fernet.decrypt(decoded)
            return decrypted.decode("utf-8")
        except Exception:
            return encrypted_data

    def encrypt_bytes(self, data: bytes) -> bytes:
        if not DB_ENCRYPTION_ENABLED or data is None:
            return data
        try:
            return self._fernet.encrypt(data)
        except Exception:
            return data

    def decrypt_bytes(self, encrypted_data: bytes) -> bytes:
        if not DB_ENCRYPTION_ENABLED or encrypted_data is None:
            return encrypted_data
        try:
            return self._fernet.decrypt(encrypted_data)
        except Exception:
            return encrypted_data


def encrypt_sensitive_field(func):
    def wrapper(self, *args, **kwargs):
        result = func(self, *args, **kwargs)
        if isinstance(result, str) and DB_ENCRYPTION_ENABLED:
            return EncryptionUtil().encrypt(result)
        return result
    return wrapper


def decrypt_sensitive_field(func):
    def wrapper(self, *args, **kwargs):
        result = func(self, *args, **kwargs)
        if isinstance(result, str) and DB_ENCRYPTION_ENABLED:
            return EncryptionUtil().decrypt(result)
        return result
    return wrapper
