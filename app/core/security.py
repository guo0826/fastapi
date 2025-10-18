from __future__ import annotations

import secrets
import time
from typing import Any, Dict, Optional

from passlib.context import CryptContext
from starlette.requests import Request

from ..settings import get_settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# Password hashing utilities

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


# CSRF utilities (session-stored token)

def ensure_csrf_token(request: Request) -> str:
    token = request.session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        request.session["csrf_token"] = token
    return token


def validate_csrf_token(request: Request, token: Optional[str]) -> bool:
    expected = request.session.get("csrf_token")
    return bool(token) and secrets.compare_digest(str(token), str(expected))


# Session helpers

def start_login_session(request: Request, user_id: int, remember_me: bool) -> None:
    settings = get_settings()
    ttl = settings.REMEMBER_ME_TTL if remember_me else settings.SESSION_TTL
    now = int(time.time())
    # Reset CSRF token on login
    request.session.clear()
    request.session.update(
        {
            "is_authenticated": True,
            "user_id": user_id,
            "login_ts": now,
            "expires_at": now + int(ttl),
            # refreshed dynamically per request if needed
            "csrf_token": secrets.token_urlsafe(32),
        }
    )


def is_session_active(request: Request) -> bool:
    expires_at = request.session.get("expires_at")
    if not expires_at:
        return False
    return int(time.time()) < int(expires_at)


def end_session(request: Request) -> None:
    request.session.clear()


# Flash messages (stored in session)

FLASH_KEY = "_flash_messages"


def add_flash(request: Request, message: str, category: str = "info") -> None:
    flashes = request.session.get(FLASH_KEY) or []
    flashes.append({"message": message, "category": category})
    request.session[FLASH_KEY] = flashes


def pop_flashes(request: Request) -> list[dict[str, Any]]:
    flashes = request.session.get(FLASH_KEY) or []
    request.session.pop(FLASH_KEY, None)
    return flashes
