from sqlalchemy import Column, Integer, String, Text, Boolean, Numeric, DateTime, ForeignKey, UniqueConstraint, CheckConstraint, func
from .database import Base

Amount = Numeric(38, 12)
def pk(): return Column(Integer, primary_key=True)
def fk(table, nullable=False): return Column(Integer, ForeignKey(table), nullable=nullable)
def stamp(): return Column(DateTime(timezone=True), nullable=False, server_default=func.now())

class Role(Base):
    __tablename__ = 'roles'
    role_id = pk()
    name = Column(String(20), unique=True, nullable=False)
    __table_args__ = (CheckConstraint("name IN ('user','employee','admin')"),)

class User(Base):
    __tablename__ = 'users'
    user_id = pk()
    role_id = fk('roles.role_id')
    name = Column(String(100), nullable=False)
    email = Column(String(254), unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    phone_encrypted = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default='active')
    created_at = stamp()
    __table_args__ = (CheckConstraint("status IN ('active','inactive')"),)

class Cryptocurrency(Base):
    __tablename__ = 'cryptocurrencies'
    crypto_id = pk()
    symbol = Column(String(12), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

class CryptoPrice(Base):
    __tablename__ = 'crypto_prices'
    price_id = pk()
    crypto_id = fk('cryptocurrencies.crypto_id')
    price_usd = Column(Amount, nullable=False)
    recorded_at = stamp()
    updated_by = fk('users.user_id', True)
    __table_args__ = (CheckConstraint('price_usd > 0'),)

class ExternalWallet(Base):
    __tablename__ = 'external_wallets'
    wallet_id = pk()
    user_id = fk('users.user_id')
    demo_wallet_code = Column(String(80), unique=True, nullable=False)
    is_connected = Column(Boolean, default=False, nullable=False)
    connected_at = Column(DateTime(timezone=True))
    __table_args__ = (UniqueConstraint('user_id'),)

class ExternalWalletBalance(Base):
    __tablename__ = 'external_wallet_balances'
    balance_id = pk()
    wallet_id = fk('external_wallets.wallet_id')
    crypto_id = fk('cryptocurrencies.crypto_id')
    amount = Column(Amount, nullable=False, default=0)
    __table_args__ = (UniqueConstraint('wallet_id','crypto_id'), CheckConstraint('amount >= 0'))

class ExchangeBalance(Base):
    __tablename__ = 'exchange_balances'
    balance_id = pk()
    user_id = fk('users.user_id')
    crypto_id = fk('cryptocurrencies.crypto_id')
    amount = Column(Amount, nullable=False, default=0)
    __table_args__ = (UniqueConstraint('user_id','crypto_id'), CheckConstraint('amount >= 0'))

class ExchangeInventory(Base):
    __tablename__ = 'exchange_inventory'
    inventory_id = pk()
    crypto_id = fk('cryptocurrencies.crypto_id')
    amount = Column(Amount, nullable=False, default=0)
    __table_args__ = (UniqueConstraint('crypto_id'), CheckConstraint('amount >= 0'))

class Transaction(Base):
    __tablename__ = 'transactions'
    transaction_id = pk()
    user_id = fk('users.user_id')
    wallet_id = fk('external_wallets.wallet_id', True)
    type = Column(String(20), nullable=False)
    from_crypto_id = fk('cryptocurrencies.crypto_id')
    to_crypto_id = fk('cryptocurrencies.crypto_id')
    amount_sent = Column(Amount, nullable=False)
    amount_received = Column(Amount, nullable=False)
    rate = Column(Amount, nullable=False)
    status = Column(String(20), nullable=False, default='completed')
    created_at = stamp()
    __table_args__ = (CheckConstraint("type IN ('DEPOSIT','WITHDRAW','BUY','CONVERT')"), CheckConstraint('amount_sent > 0 AND amount_received > 0 AND rate > 0'))

class TransactionDetail(Base):
    __tablename__ = 'transaction_details'
    detail_id = pk()
    transaction_id = fk('transactions.transaction_id')
    external_balance_id = fk('external_wallet_balances.balance_id', True)
    exchange_balance_id = fk('exchange_balances.balance_id', True)
    inventory_id = fk('exchange_inventory.inventory_id', True)
    delta = Column(Amount, nullable=False)
    before_amount = Column(Amount, nullable=False)
    after_amount = Column(Amount, nullable=False)
    __table_args__ = (CheckConstraint('(CASE WHEN external_balance_id IS NULL THEN 0 ELSE 1 END + CASE WHEN exchange_balance_id IS NULL THEN 0 ELSE 1 END + CASE WHEN inventory_id IS NULL THEN 0 ELSE 1 END) = 1'), CheckConstraint('before_amount >= 0 AND after_amount >= 0 AND after_amount = before_amount + delta'))

class AssetFreeze(Base):
    __tablename__ = 'asset_freezes'
    freeze_id = pk()
    balance_id = fk('exchange_balances.balance_id')
    frozen_by = fk('users.user_id')
    reason = Column(Text, nullable=False)
    frozen_at = stamp()
    released_by = fk('users.user_id', True)
    released_at = Column(DateTime(timezone=True))

class AuditLog(Base):
    __tablename__ = 'audit_logs'
    log_id = pk()
    actor_id = fk('users.user_id')
    target_user_id = fk('users.user_id', True)
    action = Column(String(80), nullable=False)
    details = Column(Text, nullable=False)
    created_at = stamp()

class UserSession(Base):
    __tablename__ = 'user_sessions'
    session_id = Column(String(64), primary_key=True)
    user_id = fk('users.user_id')
    created_at = stamp()
    expires_at = Column(DateTime(timezone=True), nullable=False)
    revoked_at = Column(DateTime(timezone=True))
