from __future__ import annotations

from starlette.middleware.sessions import SessionMiddleware

from ..settings import get_settings

SESSION_COOKIE_KEY = "session"


def get_session_middleware() -> SessionMiddleware:
    settings = get_settings()
    # Starlette's SessionMiddleware sets httponly by default
    return SessionMiddleware(
        app=None,  # type: ignore[arg-type]
        secret_key=settings.SECRET_KEY,
        session_cookie=settings.SESSION_COOKIE_NAME,
        same_site=settings.SESSION_COOKIE_SAMESITE,
        https_only=settings.cookie_secure,
    )
