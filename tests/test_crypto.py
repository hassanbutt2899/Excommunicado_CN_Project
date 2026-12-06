from backend.schemas import Transfer,Trade
from pydantic import ValidationError
import pytest

def test_negative_amount():
    with pytest.raises(ValidationError): Transfer(crypto_id=1,amount=-1)

def test_trade_input():
    assert Trade(from_crypto_id=4,to_crypto_id=1,amount='100').amount==100


def test_wallet_trade_flow():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from backend.database.models import (Base, Role, User, Cryptocurrency, CryptoPrice,
        ExchangeInventory, ExchangeBalance, TransactionDetail)
    from backend.services.wallet_generator import generate_wallet
    from backend.routes.transactions import transfer, trade
    from fastapi import HTTPException
    # Isolated in-memory unit test only; application uses PostgreSQL.
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        role = Role(name='user'); db.add(role); db.flush()
        user = User(role_id=role.role_id, name='Test', email='test@demo.test',
                    password_hash='unused', phone_encrypted='unused', status='active')
        db.add(user); db.flush()
        for symbol, price in [('USDT', 1), ('BTC', 64)]:
            coin = Cryptocurrency(name=symbol, symbol=symbol, is_active=True)
            db.add(coin); db.flush()
            db.add(CryptoPrice(crypto_id=coin.crypto_id, price_usd=price))
            db.add(ExchangeInventory(crypto_id=coin.crypto_id, amount=10000))
        db.flush()
        wallet = generate_wallet(db, user.user_id)
        assert generate_wallet(db, user.user_id).wallet_id == wallet.wallet_id
        wallet.is_connected = True; db.commit()
        transfer(db,user,Transfer(crypto_id=1,amount='100'),'DEPOSIT')
        trade(db,user,Trade(from_crypto_id=1,to_crypto_id=2,amount='64'),'BUY')
        transfer(db,user,Transfer(crypto_id=2,amount='0.5'),'WITHDRAW')
        with pytest.raises(HTTPException):
            transfer(db,user,Transfer(crypto_id=2,amount='100'),'WITHDRAW')
        assert db.query(TransactionDetail).count() == 8
        assert db.query(ExchangeBalance).filter_by(user_id=user.user_id,crypto_id=1).one().amount == 36
    engine.dispose()
