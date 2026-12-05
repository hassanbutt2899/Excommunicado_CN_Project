from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError

from backend.database.database import get_db
from backend.database.models import Role, User, UserSession
from backend.schemas import LoginInput, PasswordChange, ProfileUpdate, RegisterInput, ok
from backend.services.access import current_user, role_of
from backend.services.security import (COOKIE_NAME, TOKEN_MINUTES, cookie_secure, create_token,
                                       decrypt_text, encrypt_text, hash_password, new_session_id,
                                       verify_password)
from backend.services.wallet_generator import generate_wallet

router = APIRouter(prefix='/api/v1/auth', tags=['Auth'])


def create_customer(db, data):
    """Add a customer plus wallet in one transaction (also used by staff). Raises 400 on duplicate email."""
    if db.query(User).filter_by(email=data.email).first():
        raise HTTPException(400, 'Email already registered')
    role = db.query(Role).filter_by(name='user').first()
    if role is None:
        raise HTTPException(500, 'Role setup missing')
    user = User(role_id=role.role_id, name=data.name, email=data.email,
                password_hash=hash_password(data.password), phone_encrypted=encrypt_text(data.phone))
    db.add(user)
    db.flush()
    wallet = generate_wallet(db, user.user_id)
    return user, wallet


def _set_cookie(response, token):
    response.set_cookie(key=COOKIE_NAME, value=token, httponly=True, secure=cookie_secure(),
                        samesite='strict', path='/', max_age=TOKEN_MINUTES * 60)


def _clear_cookie(response):
    response.delete_cookie(key=COOKIE_NAME, path='/', httponly=True, secure=cookie_secure(), samesite='strict')


@router.post('/register', status_code=201)
def register(data: RegisterInput, db=Depends(get_db)):
    try:
        user, wallet = create_customer(db, data)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(400, 'Email already registered')
    except Exception:
        db.rollback()
        raise
    return ok(dict(user_id=user.user_id, name=user.name, email=user.email, role='user',
                   demo_wallet_code=wallet.demo_wallet_code))


@router.post('/login')
def login(data: LoginInput, response: Response, db=Depends(get_db)):
    user = db.query(User).filter_by(email=data.email).first()
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, 'Invalid email or password')
    if user.status != 'active':
        raise HTTPException(403, 'Account is inactive')
    session_id = new_session_id()
    token, expires_at = create_token(user.user_id, session_id)
    db.add(UserSession(session_id=session_id, user_id=user.user_id, expires_at=expires_at))
    db.commit()
    _set_cookie(response, token)
    return ok(dict(user_id=user.user_id, name=user.name, email=user.email, role=role_of(db, user)))


@router.post('/logout')
def logout(request: Request, response: Response, db=Depends(get_db), user=Depends(current_user)):
    session = db.get(UserSession, request.state.session_id)
    if session is not None and session.revoked_at is None:
        session.revoked_at = datetime.now(timezone.utc)
        db.commit()
    _clear_cookie(response)
    return ok()


@router.patch('/password')
def change_password(data: PasswordChange, response: Response, db=Depends(get_db), user=Depends(current_user)):
    if not verify_password(data.old_password, user.password_hash):
        raise HTTPException(400, 'Old password is incorrect')
    user.password_hash = hash_password(data.new_password)
    db.execute(update(UserSession).where(UserSession.user_id == user.user_id, UserSession.revoked_at.is_(None))
               .values(revoked_at=datetime.now(timezone.utc)))
    db.commit()
    _clear_cookie(response)
    return ok()


@router.get('/me')
def me(db=Depends(get_db), user=Depends(current_user)):
    return ok(dict(user_id=user.user_id, name=user.name, email=user.email, role=role_of(db, user), status=user.status))


def _profile(user):
    try:
        phone = decrypt_text(user.phone_encrypted)
    except ValueError:
        phone = None
    return dict(name=user.name, email=user.email, phone=phone)


@router.get('/profile')
def get_profile(user=Depends(current_user)):
    return ok(_profile(user))


@router.patch('/profile')
def update_profile(data: ProfileUpdate, db=Depends(get_db), user=Depends(current_user)):
    if data.name is not None:
        user.name = data.name.strip()
    if data.phone is not None:
        user.phone_encrypted = encrypt_text(data.phone)
    db.commit()
    return ok(_profile(user))
