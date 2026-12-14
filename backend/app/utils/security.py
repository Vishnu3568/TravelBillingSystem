import logging
from datetime import datetime, timedelta
from typing import List

import bcrypt
import jwt
from fastapi import Depends, Header, HTTPException, status

from app.config import settings

logger = logging.getLogger("security")

# Accessing the setting validates that non-development environments provide a strong key.
JWT_SECRET = settings.JWT_SECRET
if settings.is_dev and not __import__("os").getenv("JWT_SECRET"):
    logger.warning("JWT_SECRET is unset; using a process-local development key. Configure a unique secret before deployment.")


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    if not hashed_password:
        return False
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        logger.exception("Password verification failed")
        return False


def create_access_token(username: str, role: str) -> str:
    expiration_seconds = settings.JWT_EXPIRATION_MS / 1000
    now = datetime.utcnow()
    payload = {"sub": username, "role": role, "iat": now, "exp": now + timedelta(seconds=expiration_seconds)}
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def decode_access_token(token: str) -> dict:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired", headers={"WWW-Authenticate": "Bearer"})
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials", headers={"WWW-Authenticate": "Bearer"})


def get_current_user(authorization: str = Header(..., description="Bearer JWT Token")) -> dict:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authorization header must start with Bearer")
    token = authorization.split(" ", 1)[1]
    return decode_access_token(token)


class RoleChecker:
    def __init__(self, allowed_roles: List[str]):
        self.allowed_roles = [role.upper() for role in allowed_roles]

    def __call__(self, current_user: dict = Depends(get_current_user)) -> dict:
        user_role = current_user.get("role", "EMPLOYEE").upper()
        if user_role not in self.allowed_roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied: insufficient permissions")
        return current_user
