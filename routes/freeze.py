from datetime import datetime,timezone
from fastapi import APIRouter,Depends,HTTPException
from backend.database.database import get_db
from backend.database.models import ExchangeBalance,AssetFreeze,AuditLog
from backend.services.access import require_admin
from backend.schemas import FreezeInput,ok
router=APIRouter(prefix='/api/v1/freezes',tags=['Asset freezes'])
def balance(db,ident):
    b=db.query(ExchangeBalance).filter_by(balance_id=ident).with_for_update().first()
    if not b: raise HTTPException(404,'Balance not found')
    return b
@router.post('/{balance_id}',status_code=201)
def freeze(balance_id:int,data:FreezeInput,db=Depends(get_db),admin=Depends(require_admin)):
    b=balance(db,balance_id)
    if db.query(AssetFreeze).filter_by(balance_id=balance_id,released_at=None).first(): raise HTTPException(400,'Already frozen')
    db.add(AssetFreeze(balance_id=balance_id,frozen_by=admin.user_id,reason=data.reason)); db.add(AuditLog(actor_id=admin.user_id,target_user_id=b.user_id,action='FREEZE',details=data.reason)); db.commit(); return ok()
@router.patch('/{balance_id}/release')
def release(balance_id:int,db=Depends(get_db),admin=Depends(require_admin)):
    b=balance(db,balance_id); f=db.query(AssetFreeze).filter_by(balance_id=balance_id,released_at=None).first()
    if not f: raise HTTPException(404,'Active freeze not found')
    f.released_at=datetime.now(timezone.utc); f.released_by=admin.user_id; db.add(AuditLog(actor_id=admin.user_id,target_user_id=b.user_id,action='UNFREEZE',details=str(balance_id))); db.commit(); return ok()
@router.get('/')
def list_freezes(db=Depends(get_db),admin=Depends(require_admin)):
    return ok([dict(freeze_id=f.freeze_id,balance_id=f.balance_id,reason=f.reason,released_at=f.released_at) for f in db.query(AssetFreeze)])
