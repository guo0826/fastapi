from __future__ import annotations

import logging
import os
from pathlib import Path

from fastapi import FastAPI, Request, status
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlmodel import select
from starlette.middleware.sessions import SessionMiddleware

from .auth.models import User
from .auth.router import router as auth_router, templates as auth_templates
from .core.security import get_password_hash
from .db import init_db, session_scope
from .settings import get_settings

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="Enterprise Finance System")

# Ensure templates are loaded from our directory
_templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
# Inject into auth router in case it's used there
auth_templates.env = _templates.env

# Static files folder (optional, present for completeness)
if not STATIC_DIR.exists():
    STATIC_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Session Middleware
settings = get_settings()
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    session_cookie=settings.SESSION_COOKIE_NAME,
    same_site=settings.SESSION_COOKIE_SAMESITE,
    https_only=settings.cookie_secure,
)

# Routers
app.include_router(auth_router)


@app.on_event("startup")
def on_startup() -> None:
    init_db()
    # Seed admin user
    admin_email = settings.SEED_ADMIN_EMAIL
    seed_password = os.getenv("SEED_ADMIN_PASSWORD", settings.SEED_ADMIN_PASSWORD)
    with session_scope() as session:
        existing = session.exec(select(User).where(User.email == admin_email)).first()
        if not existing:
            user = User(
                email=admin_email,
                username="admin",
                password_hash=get_password_hash(seed_password),
                is_active=True,
            )
            session.add(user)
            session.commit()
            logging.getLogger(__name__).warning(
                "Seeded admin user %s with default password. Please change it.",
                admin_email,
            )


@app.get("/")
def root_redirect(request: Request):
    # Redirect to /dashboard if logged in else /login
    if request.session.get("is_authenticated"):
        return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)
    return RedirectResponse("/login", status_code=status.HTTP_302_FOUND)
