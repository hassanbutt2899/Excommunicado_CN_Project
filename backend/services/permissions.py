"""JWT/session middleware plus the staff role check.

The middleware only ever sets request.state.user_id from a fully verified token.
A missing or bad token just leaves it as None, so protected routes answer 401
through access.current_user and public routes keep working.
"""
from datetime import datetime, timezone

from fastapi import Depends, HTTPException
from starlette.concurrency import run_in_threadpool
from starlette.middleware.base import BaseHTTPMiddleware

from backend.database.database import SessionLocal, get_db
from backend.database.models import User, UserSession
from backend.services.access import current_user, role_of
from backend.services.security import COOKIE_NAME, decode_token


def _aware(dt):
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def verify_session(token):
    """Return (user_id, session_id) if the token, session and account are all valid, else None."""
    claims = decode_token(token)
    if not claims:
        return None
    user_id, session_id = int(claims["sub"]), claims["sid"]
    with SessionLocal() as db:
        session = db.get(UserSession, session_id)
        if session is None or session.user_id != user_id or session.revoked_at is not None:
            return None
        if _aware(session.expires_at) <= datetime.now(timezone.utc):
            return None
        user = db.get(User, user_id)
        if user is None or user.status != "active":
            return None
    return user_id, session_id


class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        request.state.user_id = None
        request.state.session_id = None
        token = request.cookies.get(COOKIE_NAME)
        if token:
            result = await run_in_threadpool(verify_session, token)
            if result:
                request.state.user_id, request.state.session_id = result
        return await call_next(request)


def require_staff(user: User = Depends(current_user), db=Depends(get_db)):
    """Employee or admin. Customers get 403."""
    if role_of(db, user) not in ("employee", "admin"):
        raise HTTPException(403, "Staff only")
    return user
