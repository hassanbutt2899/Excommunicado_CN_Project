from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session
from backend.database.database import get_db
from backend.database.models import User, Role

def current_user(request: Request, db: Session = Depends(get_db)):
    # Student B sets request.state.user_id after verifying JWT and session.
    uid = getattr(request.state, 'user_id', None)
    user = db.get(User,uid) if uid is not None else None
    if not user or user.status != 'active': raise HTTPException(401,'Not logged in')
    return user

def role_of(db,user): return db.get(Role,user.role_id).name

def require_admin(user: User = Depends(current_user), db: Session = Depends(get_db)):
    if role_of(db,user) != 'admin': raise HTTPException(403,'Admins only')
    return user

def require_customer(user: User = Depends(current_user), db: Session = Depends(get_db)):
    if role_of(db,user) != 'user': raise HTTPException(403,'Customer accounts only')
    return user
