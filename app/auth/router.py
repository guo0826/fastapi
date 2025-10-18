from __future__ import annotations

import time
from typing import Annotated, Dict, Optional, Tuple

from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select

from ..core.security import (
    add_flash,
    ensure_csrf_token,
    end_session,
    start_login_session,
    validate_csrf_token,
    verify_password,
)
from ..db import get_session
from ..dependencies import get_current_user
from ..settings import get_settings
from .models import User

router = APIRouter()

# Templates will be injected from main, but keep a fallback for isolation
templates = Jinja2Templates(directory="app/templates")

# Naive in-memory rate limiter for login POST
# key: (ip, identifier)
_rate_limit: Dict[Tuple[str, str], Dict[str, float]] = {}


def _rate_limit_check(ip: str, identifier: str) -> Optional[float]:
    settings = get_settings()
    key = (ip, identifier)
    data = _rate_limit.get(key)
    now = time.time()
    # Clean expired windows
    if data and now - data.get("first_ts", now) > settings.LOGIN_RATE_LIMIT_WINDOW:
        _rate_limit.pop(key, None)
        data = None
    if not data:
        return None
    blocked_until = data.get("blocked_until", 0.0)
    if now < blocked_until:
        return blocked_until - now
    return None


def _rate_limit_fail(ip: str, identifier: str) -> None:
    settings = get_settings()
    key = (ip, identifier)
    now = time.time()
    data = _rate_limit.get(key)
    if not data:
        _rate_limit[key] = {
            "first_ts": now,
            "failures": 1.0,
            "blocked_until": 0.0,
        }
        return
    data["failures"] = data.get("failures", 0.0) + 1.0
    # Apply backoff once failures exceed attempts within window
    if data["failures"] >= float(settings.LOGIN_RATE_LIMIT_ATTEMPTS):
        exponent = max(0.0, data["failures"] - float(settings.LOGIN_RATE_LIMIT_ATTEMPTS))
        backoff = float(settings.LOGIN_BACKOFF_SECONDS) * (2.0 ** exponent)
        data["blocked_until"] = now + backoff


@router.get("/login", response_class=HTMLResponse)
async def login_get(request: Request) -> HTMLResponse:
    ensure_csrf_token(request)
    flashes = []
    try:
        flashes = request.session.get("_flash_messages", [])  # type: ignore[assignment]
        request.session.pop("_flash_messages", None)
    except Exception:
        flashes = []
    return templates.TemplateResponse(
        "login.html",
        {
            "request": request,
            "csrf_token": request.session.get("csrf_token"),
            "flashes": flashes,
            "logo_url": None,
        },
    )


@router.post("/login")
async def login_post(
    request: Request,
    db: Annotated[Session, Depends(get_session)],
    identifier: Annotated[str, Form(min_length=3)],
    password: Annotated[str, Form(min_length=1)],
    remember_me: Annotated[Optional[str], Form()] = None,  # checkbox
    csrf_token: Annotated[Optional[str], Form(alias="csrf_token")] = None,
):
    client_host = request.client.host if request.client else "unknown"
    if (remaining := _rate_limit_check(client_host, identifier)) is not None:
        # Do not reveal details; generic error
        return HTMLResponse(
            templates.get_template("login.html").render(
                {
                    "request": request,
                    "csrf_token": ensure_csrf_token(request),
                    "flashes": [
                        {
                            "message": "尝试次数过多，请稍后再试",
                            "category": "error",
                        }
                    ],
                    "logo_url": None,
                }
            ),
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        )

    if not validate_csrf_token(request, csrf_token):
        return HTMLResponse(
            templates.get_template("login.html").render(
                {
                    "request": request,
                    "csrf_token": ensure_csrf_token(request),
                    "flashes": [
                        {"message": "CSRF 校验失败", "category": "error"}
                    ],
                    "logo_url": None,
                }
            ),
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    # Find user by email or username
    stmt = select(User).where(
        (User.email == identifier) | (User.username == identifier)
    )
    user = db.exec(stmt).first()

    if not user or not user.is_active or not verify_password(password, user.password_hash):
        _rate_limit_fail(client_host, identifier)
        return HTMLResponse(
            templates.get_template("login.html").render(
                {
                    "request": request,
                    "csrf_token": ensure_csrf_token(request),
                    "flashes": [
                        {"message": "账号或密码错误", "category": "error"}
                    ],
                    "logo_url": None,
                }
            ),
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    # Success
    start_login_session(request, user_id=int(user.id), remember_me=bool(remember_me))
    return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)


@router.post("/logout")
async def logout(request: Request) -> RedirectResponse:
    end_session(request)
    add_flash(request, "您已登出", "info")
    return RedirectResponse("/login", status_code=status.HTTP_302_FOUND)


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    user: Annotated[User, Depends(get_current_user)],
) -> HTMLResponse:
    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "user": user,
            "flashes": [],
        },
    )


@router.get("/forgot-password", response_class=HTMLResponse)
async def forgot_password(request: Request) -> HTMLResponse:
    # Placeholder
    return HTMLResponse("Not Implemented", status_code=status.HTTP_501_NOT_IMPLEMENTED)
