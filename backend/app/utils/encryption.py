from cryptography.fernet import Fernet
from app.config import settings

# Initialize cipher with encryption key
cipher = Fernet(settings.ENCRYPTION_KEY.encode())


def encrypt_token(token: str) -> str:
    """Encrypt a token (e.g., OAuth tokens)."""
    return cipher.encrypt(token.encode()).decode()


def decrypt_token(encrypted_token: str) -> str:
    """Decrypt a token."""
    return cipher.decrypt(encrypted_token.encode()).decode()
