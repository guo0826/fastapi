from __future__ import annotations

import time
from typing import Annotated, Optional

from fastapi import Depends, HTTPException, Request, status
from sqlmodel import Session, select

from .auth.models import User
from .core.security import add_flash, is_session_active
from .db import get_session


def _get_user_from_session(request: Request, db: Session) -> Optional[User]:
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    stmt = select(User).where(User.id == user_id)
    result = db.exec(stmt).first()
    return result


def get_current_user(
    request: Request, db: Annotated[Session, Depends(get_session)]
) -> User:
    if not is_session_active(request):
        add_flash(request, "请先登录", "warning")
        raise HTTPException(
            status_code=status.HTTP_302_FOUND,
            headers={"Location": "/login"},
        )
    user = _get_user_from_session(request, db)
    if not user or not user.is_active:
        add_flash(request, "请先登录", "warning")
        raise HTTPException(
            status_code=status.HTTP_302_FOUND,
            headers={"Location": "/login"},
        )
    # Optionally refresh the session expiry on activity (sliding)
    expires_at = request.session.get("expires_at")
    if expires_at and int(expires_at) - int(time.time()) < 300:  # refresh if <5min left
        # Don't change total TTL too much; keep it simple and extend by 5min chunks
        request.session["expires_at"] = int(time.time()) + 300
    return user
