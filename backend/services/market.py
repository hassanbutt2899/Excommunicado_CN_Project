from decimal import Decimal, ROUND_HALF_UP, localcontext
from random import uniform
from backend.database.models import CryptoPrice, Cryptocurrency

def current_price(db, crypto_id):
    return db.query(CryptoPrice).filter_by(crypto_id=crypto_id).order_by(CryptoPrice.recorded_at.desc(),CryptoPrice.price_id.desc()).first()

def update_prices(db):
    with localcontext() as ctx:
        ctx.prec = 80
        _update_prices(db)

def _update_prices(db):
    for coin in db.query(Cryptocurrency).filter_by(is_active=True).all():
        old = current_price(db, coin.crypto_id)
        if old:
            price = Decimal(1) if coin.symbol == 'USDT' else max(Decimal('0.000000000001'),(old.price_usd * Decimal(str(uniform(.99,1.01)))).quantize(Decimal('0.000000000001'),rounding=ROUND_HALF_UP))
            db.add(CryptoPrice(crypto_id=coin.crypto_id,price_usd=price))
    db.commit()
