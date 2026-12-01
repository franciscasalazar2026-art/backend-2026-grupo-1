import hashlib
import os
import secrets
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher


def obtener_secreto_jwt() -> str:
    secreto = os.getenv("JWT_SECRET_KEY")

    if not secreto:
        raise RuntimeError(
            "Falta JWT_SECRET_KEY. Configura una clave segura en el archivo .env."
        )

    if len(secreto.encode("utf-8")) < 32:
        raise RuntimeError(
            "JWT_SECRET_KEY debe contener al menos 32 bytes."
        )

    return secreto


JWT_SECRET_KEY = obtener_secreto_jwt()

JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

if JWT_ALGORITHM != "HS256":
    raise RuntimeError("JWT_ALGORITHM debe ser HS256.")

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15")
)
REFRESH_TOKEN_EXPIRE_DAYS = int(
    os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7")
)
RECOVERY_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("RECOVERY_TOKEN_EXPIRE_MINUTES", "10")
)

if min(
    ACCESS_TOKEN_EXPIRE_MINUTES,
    REFRESH_TOKEN_EXPIRE_DAYS,
    RECOVERY_TOKEN_EXPIRE_MINUTES,
) <= 0:
    raise RuntimeError("Los tiempos de expiración deben ser mayores que cero.")


password_hasher = PasswordHash((Argon2Hasher(),))


def hash_password(password: str) -> str:
    # Genera un hash Argon2id seguro a partir de una contraseña en texto plano
    return password_hasher.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    # Verifica que una contraseña en texto plano coincida con un hash Argon2id almacenado
    return password_hasher.verify(plain_password, hashed_password)


def hash_token(token: str) -> str:
    # Genera un hash SHA-256 seguro a partir de un token opaco
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_access_token(
    subject: str | int,
    role: str,
    token_version: int = 1,
    expires_delta: timedelta | None = None,
) -> str:
    # Emite un Access JWT firmado con expiración corta y propósito 'access'
    now = datetime.now(UTC)
    expire = now + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    payload: dict[str, Any] = {
        "sub": str(subject),
        "role": role,
        "ver": token_version,
        "type": "access",
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def create_recovery_token(
    subject: str | int,
    expires_delta: timedelta | None = None,
    *,
    token_version: int = 1,
) -> tuple[str, str, datetime]:
    # Emite un Recovery JWT firmado con expiración corta y propósito 'recovery', devolviendo el token, su jti y fecha de expiración
    now = datetime.now(UTC)
    expire = now + (expires_delta or timedelta(minutes=RECOVERY_TOKEN_EXPIRE_MINUTES))
    jti = str(uuid.uuid4())
    payload: dict[str, Any] = {
        "sub": str(subject),
        "jti": jti,
        "ver": token_version,
        "type": "recovery",
        "iat": now,
        "exp": expire,
    }
    token = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    return token, jti, expire


def decode_and_validate_token(token: str, expected_type: str) -> dict[str, Any]:
    # Decodifica un JWT y valida su propósito y expiración, lanzando ValueError si es inválido
    try:
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
            options={"require": ["exp", "sub", "type", "iat"]},
        )
    except InvalidTokenError as exc:
        raise ValueError("Token inválido o expirado") from exc

    if payload.get("type") != expected_type:
        raise ValueError(f"Propósito de token inválido: se esperaba '{expected_type}'")

    return payload


def generate_opaque_refresh_token() -> tuple[str, str, datetime]:
    # Genera un token de refresco opaco seguro, su hash y fecha de expiración
    raw_token = secrets.token_urlsafe(48)
    hashed = hash_token(raw_token)
    expires_at = datetime.now(UTC) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    return raw_token, hashed, expires_at
