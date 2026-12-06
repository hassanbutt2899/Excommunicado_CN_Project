from decimal import Decimal
from pydantic import BaseModel, Field

class CoinInput(BaseModel):
    symbol: str = Field(pattern=r'^[A-Z0-9]{2,12}$')
    name: str = Field(min_length=1,max_length=100)
    price: Decimal = Field(gt=0,max_digits=38,decimal_places=12)
    inventory: Decimal = Field(default=0,ge=0,max_digits=38,decimal_places=12)
class CoinPatch(BaseModel):
    name: str | None = Field(default=None,min_length=1,max_length=100)
    is_active: bool | None = None
class WalletConnect(BaseModel):
    demo_wallet_code: str = Field(pattern=r'^DEMO-[A-Za-z0-9-]+$',max_length=80)
class Transfer(BaseModel):
    crypto_id: int = Field(gt=0)
    amount: Decimal = Field(gt=0,max_digits=38,decimal_places=12)
class Trade(BaseModel):
    from_crypto_id: int = Field(gt=0)
    to_crypto_id: int = Field(gt=0)
    amount: Decimal = Field(gt=0,max_digits=38,decimal_places=12)
class FreezeInput(BaseModel):
    reason: str = Field(min_length=1,max_length=500)
class PriceInput(BaseModel):
    price: Decimal = Field(gt=0,max_digits=38,decimal_places=12)

def ok(data=None): return {'success': True, 'data': data, 'error': None}


# ---------- Student B: auth and user administration ----------
import re
from typing import Literal
from pydantic import ConfigDict, field_validator, model_validator

# EmailStr is not used: email-validator rejects the .test domain used by the demo accounts.
EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
PHONE_RE = re.compile(r'^\+?[0-9][0-9 \-]{5,18}[0-9]$')

def _email(v: str) -> str:
    v = v.strip().lower()
    if len(v) > 254 or not EMAIL_RE.match(v): raise ValueError('Enter a valid email address')
    return v
def _phone(v: str) -> str:
    v = v.strip()
    if not PHONE_RE.match(v): raise ValueError('Enter a valid phone number (digits, spaces, dashes, optional +)')
    return v
def _password(v: str) -> str:
    if len(v) < 8: raise ValueError('Password must be at least 8 characters')
    if len(v.encode('utf-8')) > 72: raise ValueError('Password must be at most 72 bytes')
    if not (any(c.isalpha() for c in v) and any(c.isdigit() for c in v)): raise ValueError('Password needs at least one letter and one digit')
    return v

class RegisterInput(BaseModel):
    model_config = ConfigDict(extra='forbid')   # a "role" field in the body is rejected with 400
    name: str = Field(min_length=1, max_length=100)
    email: str
    password: str
    phone: str
    @field_validator('email')
    @classmethod
    def check_email(cls, v): return _email(v)
    @field_validator('password')
    @classmethod
    def check_password(cls, v): return _password(v)
    @field_validator('phone')
    @classmethod
    def check_phone(cls, v): return _phone(v)
    @field_validator('name')
    @classmethod
    def _n(cls, v):
        v = v.strip()
        if not v: raise ValueError('Name cannot be empty')
        return v

class LoginInput(BaseModel):
    email: str = Field(min_length=1, max_length=254)
    password: str = Field(min_length=1, max_length=200)
    @field_validator('email')
    @classmethod
    def _e(cls, v): return v.strip().lower()

class PasswordChange(BaseModel):
    old_password: str = Field(min_length=1, max_length=200)
    new_password: str
    @field_validator('new_password')
    @classmethod
    def check_password(cls, v): return _password(v)

class ProfileUpdate(BaseModel):
    model_config = ConfigDict(extra='forbid')
    name: str | None = Field(default=None, min_length=1, max_length=100)
    phone: str | None = None
    @field_validator('name')
    @classmethod
    def _name(cls, v):
        if v is not None and not v.strip(): raise ValueError('Name cannot be empty')
        return v.strip() if v is not None else None
    @field_validator('phone')
    @classmethod
    def _ph(cls, v): return None if v is None else _phone(v)
    @model_validator(mode='after')
    def _any(self):
        if self.name is None and self.phone is None: raise ValueError('Provide name or phone')
        return self

class StaffCreateUser(RegisterInput):
    role: Literal['user', 'employee'] = 'user'

class StatusUpdate(BaseModel):
    status: Literal['active', 'inactive']

class InventoryInput(BaseModel):
    amount: Decimal = Field(ge=0, max_digits=38, decimal_places=12)
