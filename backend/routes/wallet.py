from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from backend.database.database import get_db
from backend.database.models import ExternalWallet, ExternalWalletBalance, ExchangeBalance, AssetFreeze
from backend.services.access import require_customer
from backend.schemas import WalletConnect, ok
router = APIRouter(prefix='/api/v1/wallets',tags=['Wallets'])

def owned(db,user):
    wallet = db.query(ExternalWallet).filter_by(user_id=user.user_id).first()
    if not wallet: raise HTTPException(404,'Wallet not found')
    return wallet

@router.get('/')
def wallets(db=Depends(get_db),user=Depends(require_customer)):
    w=owned(db,user)
    return ok(dict(wallet_id=w.wallet_id,demo_wallet_code=w.demo_wallet_code,is_connected=w.is_connected))

@router.post('/connect')
def connect(data:WalletConnect,db=Depends(get_db),user=Depends(require_customer)):
    w=owned(db,user)
    if w.demo_wallet_code != data.demo_wallet_code: raise HTTPException(404,'Demo wallet not found')
    w.is_connected=True; w.connected_at=datetime.now(timezone.utc); db.commit()
    return ok({'connected':True})

@router.patch('/disconnect')
def disconnect(db=Depends(get_db),user=Depends(require_customer)):
    w=owned(db,user); w.is_connected=False; w.connected_at=None; db.commit(); return ok({'connected':False})

@router.get('/external/balances')
def external(db=Depends(get_db),user=Depends(require_customer)):
    w=owned(db,user)
    if not w.is_connected: raise HTTPException(400,'Connect wallet first')
    return ok([dict(crypto_id=b.crypto_id,amount=str(b.amount)) for b in db.query(ExternalWalletBalance).filter_by(wallet_id=w.wallet_id)])

@router.get('/exchange/balances')
def exchange(db=Depends(get_db),user=Depends(require_customer)):
    return ok([dict(crypto_id=b.crypto_id,amount=str(b.amount),is_frozen=db.query(AssetFreeze).filter_by(balance_id=b.balance_id,released_at=None).first() is not None) for b in db.query(ExchangeBalance).filter_by(user_id=user.user_id)])
