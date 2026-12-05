from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError

from backend.database.database import get_db
from backend.database.models import Role, User, UserSession
from backend.routes.auth import create_customer
from backend.schemas import StaffCreateUser, StatusUpdate, ok
from backend.services.access import role_of
from backend.services.audit import log_action
from backend.services.permissions import require_staff
from backend.services.security import encrypt_text, hash_password

router = APIRouter(prefix='/api/v1/admin/users', tags=['User administration'])

MANAGEABLE = {'employee': ('user',), 'admin': ('user', 'employee')}


def _row(db, u):
    return dict(user_id=u.user_id, name=u.name, email=u.email, role=role_of(db, u), status=u.status,
                created_at=u.created_at)


@router.get('/')
def list_users(db=Depends(get_db), staff=Depends(require_staff)):
    allowed = MANAGEABLE[role_of(db, staff)]
    users = (db.query(User).join(Role, Role.role_id == User.role_id)
             .filter(Role.name.in_(allowed)).order_by(User.user_id).all())
    return ok([_row(db, u) for u in users])


@router.post('/', status_code=201)
def create_user(data: StaffCreateUser, db=Depends(get_db), staff=Depends(require_staff)):
    if data.role not in MANAGEABLE[role_of(db, staff)]:
        raise HTTPException(403, 'You cannot create this kind of account')
    try:
        if data.role == 'user':
            user, wallet = create_customer(db, data)
            code = wallet.demo_wallet_code
        else:
            if db.query(User).filter_by(email=data.email).first():
                raise HTTPException(400, 'Email already registered')
            role = db.query(Role).filter_by(name=data.role).first()
            user = User(role_id=role.role_id, name=data.name, email=data.email,
                        password_hash=hash_password(data.password), phone_encrypted=encrypt_text(data.phone))
            db.add(user)
            db.flush()
            code = None   # staff accounts do not get customer wallets
        log_action(db, staff.user_id, 'CREATE_USER', f'role={data.role}', user.user_id)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(400, 'Email already registered')
    except Exception:
        db.rollback()
        raise
    result = _row(db, user)
    if code:
        result['demo_wallet_code'] = code
    return ok(result)


@router.patch('/{user_id}/status')
def set_status(user_id: int, data: StatusUpdate, db=Depends(get_db), staff=Depends(require_staff)):
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(404, 'User not found')
    if target.user_id == staff.user_id:
        raise HTTPException(403, 'You cannot change your own account status')
    if role_of(db, target) not in MANAGEABLE[role_of(db, staff)]:
        raise HTTPException(403, 'You cannot manage this account')
    try:
        target.status = data.status
        if data.status == 'inactive':
            db.execute(update(UserSession).where(UserSession.user_id == target.user_id,
                                                 UserSession.revoked_at.is_(None))
                       .values(revoked_at=datetime.now(timezone.utc)))
        action = 'DEACTIVATE_USER' if data.status == 'inactive' else 'ACTIVATE_USER'
        log_action(db, staff.user_id, action, f'status={data.status}', target.user_id)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return ok(_row(db, target))

@router.delete('/{user_id}')
def remove_user(user_id: int, db=Depends(get_db), staff=Depends(require_staff)):
    return set_status(user_id, StatusUpdate(status='inactive'), db, staff)
