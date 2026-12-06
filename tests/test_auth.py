import pytest
pytest.importorskip('bcrypt')
pytest.importorskip('jwt')
from cryptography.fernet import Fernet
from backend.services.security import hash_password, verify_password, encrypt_text, decrypt_text, create_token, decode_token

def test_crypto_helpers(monkeypatch):
    monkeypatch.setenv('FERNET_KEY',Fernet.generate_key().decode())
    monkeypatch.setenv('JWT_SECRET','test-only-secret-long-enough-for-hs256')
    digest=hash_password('DemoPass123')
    assert digest!='DemoPass123' and verify_password('DemoPass123',digest)
    assert not verify_password('wrong',digest)
    encrypted=encrypt_text('0300-0000000')
    assert encrypted!='0300-0000000' and decrypt_text(encrypted)=='0300-0000000'
    token,_=create_token(1,'test-session')
    assert decode_token(token)['sub']=='1'
    assert decode_token(token+'invalid') is None
