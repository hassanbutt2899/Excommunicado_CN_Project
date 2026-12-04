from decimal import Decimal, ROUND_DOWN
from fastapi import APIRouter, Depends, HTTPException
from backend.database.database import get_db
from backend.database.models import *
from backend.services.access import current_user, require_customer, role_of
from backend.services.market import current_price
from backend.schemas import Transfer, Trade, ok
router=APIRouter(prefix='/api/v1/transactions',tags=['Transactions'])
UNIT=Decimal('0.000000000001')

def locked(db, model, **filters):
    row=db.query(model).filter_by(**filters).with_for_update().first()
    if not row: raise HTTPException(404,'Balance or wallet not found')
    return row

def check_frozen(db,b):
    if db.query(AssetFreeze).filter_by(balance_id=b.balance_id,released_at=None).first(): raise HTTPException(403,'Asset is frozen')

def move(db,t,row,delta):
    before=row.amount; after=before+delta
    if after<0: raise HTTPException(400,'Insufficient balance or inventory')
    keys={ExternalWalletBalance:'external_balance_id',ExchangeBalance:'exchange_balance_id',ExchangeInventory:'inventory_id'}
    key=keys[type(row)]; ident=row.inventory_id if isinstance(row,ExchangeInventory) else row.balance_id
    row.amount=after
    db.add(TransactionDetail(transaction_id=t.transaction_id,delta=delta,before_amount=before,after_amount=after,**{key:ident}))

def transfer(db,user,data,kind):
    try:
        w=locked(db,ExternalWallet,user_id=user.user_id)
        if not w.is_connected: raise HTTPException(400,'Connect wallet first')
        e=locked(db,ExchangeBalance,user_id=user.user_id,crypto_id=data.crypto_id)
        x=locked(db,ExternalWalletBalance,wallet_id=w.wallet_id,crypto_id=data.crypto_id)
        check_frozen(db,e)
        coin=db.get(Cryptocurrency,data.crypto_id)
        if kind=='DEPOSIT' and not coin.is_active: raise HTTPException(400,'Coin disabled')
        t=Transaction(user_id=user.user_id,wallet_id=w.wallet_id,type=kind,from_crypto_id=data.crypto_id,to_crypto_id=data.crypto_id,amount_sent=data.amount,amount_received=data.amount,rate=1,status='completed')
        db.add(t); db.flush()
        sign=1 if kind=='DEPOSIT' else -1
        move(db,t,e,sign*data.amount); move(db,t,x,-sign*data.amount); db.commit()
        return t.transaction_id
    except Exception:
        db.rollback(); raise

def trade(db,user,data,kind):
    try:
        ids=[data.from_crypto_id,data.to_crypto_id]
        if ids[0]==ids[1]: raise HTTPException(400,'Select different coins')
        coins=[db.get(Cryptocurrency,i) for i in ids]
        if any(c is None or not c.is_active for c in coins): raise HTTPException(400,'Unsupported coin')
        if kind=='BUY' and coins[0].symbol!='USDT': raise HTTPException(400,'Buy using simulated USDT')
        balances={i:locked(db,ExchangeBalance,user_id=user.user_id,crypto_id=i) for i in sorted(ids)}
        inventory={i:locked(db,ExchangeInventory,crypto_id=i) for i in sorted(ids)}
        for b in balances.values(): check_frozen(db,b)
        prices=[current_price(db,i) for i in ids]
        if any(p is None for p in prices): raise HTTPException(400,'Price unavailable')
        rate=prices[0].price_usd/prices[1].price_usd
        received=(data.amount*rate).quantize(UNIT,rounding=ROUND_DOWN)
        if received<=0 or rate.quantize(UNIT)<=0: raise HTTPException(400,'Trade too small')
        t=Transaction(user_id=user.user_id,type=kind,from_crypto_id=ids[0],to_crypto_id=ids[1],amount_sent=data.amount,amount_received=received,rate=rate.quantize(UNIT),status='completed')
        db.add(t); db.flush()
        move(db,t,balances[ids[0]],-data.amount); move(db,t,balances[ids[1]],received)
        move(db,t,inventory[ids[0]],data.amount); move(db,t,inventory[ids[1]],-received)
        db.commit(); return t.transaction_id
    except Exception:
        db.rollback(); raise

@router.post('/deposit',status_code=201)
def deposit(data:Transfer,db=Depends(get_db),user=Depends(require_customer)): return ok({'transaction_id':transfer(db,user,data,'DEPOSIT')})
@router.post('/withdraw',status_code=201)
def withdraw(data:Transfer,db=Depends(get_db),user=Depends(require_customer)): return ok({'transaction_id':transfer(db,user,data,'WITHDRAW')})
@router.post('/buy',status_code=201)
def buy(data:Trade,db=Depends(get_db),user=Depends(require_customer)): return ok({'transaction_id':trade(db,user,data,'BUY')})
@router.post('/convert',status_code=201)
def convert(data:Trade,db=Depends(get_db),user=Depends(require_customer)): return ok({'transaction_id':trade(db,user,data,'CONVERT')})
@router.get('/')
def history(db=Depends(get_db),user=Depends(current_user)):
    q=db.query(Transaction)
    if role_of(db,user)=='user': q=q.filter_by(user_id=user.user_id)
    return ok([dict(transaction_id=t.transaction_id,user_id=t.user_id,type=t.type,from_crypto_id=t.from_crypto_id,to_crypto_id=t.to_crypto_id,amount_sent=str(t.amount_sent),amount_received=str(t.amount_received),created_at=t.created_at) for t in q.order_by(Transaction.transaction_id.desc()).limit(200)])
