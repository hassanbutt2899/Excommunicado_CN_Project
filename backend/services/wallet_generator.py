from secrets import token_hex
from random import SystemRandom
from decimal import Decimal
from backend.database.models import Cryptocurrency, ExternalWallet, ExternalWalletBalance, ExchangeBalance

def generate_wallet(db, user_id):
    """Called once by registration, within the same database transaction."""
    existing = db.query(ExternalWallet).filter_by(user_id=user_id).first()
    if existing: return existing
    wallet = ExternalWallet(user_id=user_id, demo_wallet_code='DEMO-'+token_hex(16), is_connected=False)
    db.add(wallet); db.flush()
    rng = SystemRandom()
    for coin in db.query(Cryptocurrency).all():
        amount = Decimal(rng.randint(100,100000))/1000 if coin.is_active else Decimal(0)
        if coin.symbol == 'USDT': amount = Decimal(rng.randint(1000,20000))
        db.add(ExternalWalletBalance(wallet_id=wallet.wallet_id, crypto_id=coin.crypto_id, amount=amount))
        db.add(ExchangeBalance(user_id=user_id, crypto_id=coin.crypto_id, amount=0))
    db.flush()
    return wallet
