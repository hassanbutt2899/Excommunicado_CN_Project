from fastapi import APIRouter,Depends
from backend.database.database import get_db
from backend.database.models import ExchangeInventory
from backend.services.access import require_admin
from backend.schemas import ok
router=APIRouter(prefix='/api/v1/inventory',tags=['Inventory'])
@router.get('/')
def inventory(db=Depends(get_db),admin=Depends(require_admin)):
    return ok([dict(crypto_id=r.crypto_id,amount=str(r.amount)) for r in db.query(ExchangeInventory)])
