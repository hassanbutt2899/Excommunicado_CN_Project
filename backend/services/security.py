"""Password hashing (bcrypt), field encryption (Fernet) and JWT (HS256) helpers."""
import os
import uuid
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from cryptography.fernet import Fernet, InvalidToken
from dotenv import load_dotenv

load_dotenv()

ALGORITHM = "HS256"          # fixed on purpose, never read from the token
TOKEN_MINUTES = 20           # project rule: 15 to 30 minutes
COOKIE_NAME = "token"


def _secret(name):
    value = os.getenv(name, "")
    if not value or value.startswith("replace_with"):
        raise RuntimeError(f"{name} is not set in .env")
    return value


def cookie_secure():
    """COOKIE_SECURE from .env as a real boolean (false for local HTTP)."""
    return os.getenv("COOKIE_SECURE", "false").strip().lower() in ("1", "true", "yes")


# ---------- bcrypt ----------
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


# ---------- Fernet ----------
def encrypt_text(plain: str) -> str:
    return Fernet(_secret("FERNET_KEY").encode()).encrypt(plain.encode("utf-8")).decode("utf-8")


def decrypt_text(token: str) -> str:
    try:
        return Fernet(_secret("FERNET_KEY").encode()).decrypt(token.encode("utf-8")).decode("utf-8")
    except InvalidToken:
        raise ValueError("Stored value could not be decrypted")


# ---------- JWT ----------
def new_session_id() -> str:
    return uuid.uuid4().hex


def create_token(user_id: int, session_id: str):
    """Return (jwt_string, expires_at). Claims: sub, sid, iat, exp. No secrets inside."""
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=TOKEN_MINUTES)
    payload = {"sub": str(user_id), "sid": session_id, "iat": now, "exp": expires_at}
    return jwt.encode(payload, _secret("JWT_SECRET"), algorithm=ALGORITHM), expires_at


def decode_token(token: str):
    """Return the claims dict, or None if the token is missing, forged, expired or malformed."""
    if not token:
        return None
    try:
        claims = jwt.decode(
            token,
            _secret("JWT_SECRET"),
            algorithms=[ALGORITHM],
            options={"require": ["sub", "sid", "iat", "exp"]},
        )
        if int(claims["sub"]) <= 0 or not isinstance(claims["sid"], str) or not claims["sid"]:
            return None
        return claims
    except (jwt.PyJWTError, ValueError, TypeError):
        return None
