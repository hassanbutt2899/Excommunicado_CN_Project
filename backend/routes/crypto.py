from fastapi import APIRouter, Depends, HTTPException
from backend.database.database import get_db
from backend.database.models import Cryptocurrency, CryptoPrice, ExchangeInventory, ExternalWallet, ExternalWalletBalance, ExchangeBalance, AuditLog
from backend.services.access import require_admin
from backend.services.market import current_price
from backend.schemas import CoinInput, CoinPatch, PriceInput, ok
router=APIRouter(prefix='/api/v1/crypto',tags=['Market'])

@router.get('/')
def coins(db=Depends(get_db)):
    result=[]
    for c in db.query(Cryptocurrency).filter_by(is_active=True):
        p=current_price(db,c.crypto_id)
        result.append(dict(crypto_id=c.crypto_id,symbol=c.symbol,name=c.name,price_usd=str(p.price_usd) if p else None))
    return ok(result)

@router.get('/{crypto_id}/prices')
def prices(crypto_id:int,db=Depends(get_db)):
    if not db.get(Cryptocurrency,crypto_id): raise HTTPException(404,'Coin not found')
    rows=db.query(CryptoPrice).filter_by(crypto_id=crypto_id).order_by(CryptoPrice.recorded_at.desc(),CryptoPrice.price_id.desc()).limit(200).all()
    return ok([dict(price_usd=str(p.price_usd),recorded_at=p.recorded_at) for p in reversed(rows)])

@router.post('/',status_code=201)
def add(data:CoinInput,db=Depends(get_db),admin=Depends(require_admin)):
    if db.query(Cryptocurrency).filter_by(symbol=data.symbol).first(): raise HTTPException(400,'Symbol exists')
    c=Cryptocurrency(symbol=data.symbol,name=data.name,is_active=True); db.add(c); db.flush()
    db.add(CryptoPrice(crypto_id=c.crypto_id,price_usd=data.price,updated_by=admin.user_id))
    db.add(ExchangeInventory(crypto_id=c.crypto_id,amount=data.inventory))
    for w in db.query(ExternalWallet):
        db.add(ExternalWalletBalance(wallet_id=w.wallet_id,crypto_id=c.crypto_id,amount=0)); db.add(ExchangeBalance(user_id=w.user_id,crypto_id=c.crypto_id,amount=0))
    db.add(AuditLog(actor_id=admin.user_id,action='ADD_COIN',details=data.symbol)); db.commit(); return ok({'crypto_id':c.crypto_id})

@router.patch('/{crypto_id}')
def edit(crypto_id:int,data:CoinPatch,db=Depends(get_db),admin=Depends(require_admin)):
    c=db.get(Cryptocurrency,crypto_id)
    if not c: raise HTTPException(404,'Coin not found')
    for key,value in data.model_dump(exclude_none=True).items(): setattr(c,key,value)
    db.add(AuditLog(actor_id=admin.user_id,action='EDIT_COIN',details=c.symbol)); db.commit(); return ok({'crypto_id':crypto_id})

@router.delete('/{crypto_id}')
def remove(crypto_id:int,db=Depends(get_db),admin=Depends(require_admin)):
    return edit(crypto_id,CoinPatch(is_active=False),db,admin)

@router.post('/{crypto_id}/prices',status_code=201)
def set_price(crypto_id:int,data:PriceInput,db=Depends(get_db),admin=Depends(require_admin)):
    if not db.get(Cryptocurrency,crypto_id): raise HTTPException(404,'Coin not found')
    db.add(CryptoPrice(crypto_id=crypto_id,price_usd=data.price,updated_by=admin.user_id)); db.add(AuditLog(actor_id=admin.user_id,action='SET_PRICE',details=f'{crypto_id}: {data.price}')); db.commit(); return ok()
