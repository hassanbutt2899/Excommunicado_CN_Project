"""Run against a disposable PostgreSQL database seeded with the demo records.
Set RUN_PG_INTEGRATION=1 only on a fresh test database; this test inserts a user.
"""
import os
import uuid
import pytest
pytestmark=pytest.mark.skipif(os.getenv('RUN_PG_INTEGRATION')!='1',reason='Requires seeded disposable PostgreSQL database')

def test_full_api():
    from fastapi.testclient import TestClient
    from backend.main import app
    from backend.database.database import engine
    assert engine.dialect.name=='postgresql'
    with TestClient(app) as c:
        assert c.get('/api/v1/health').json()['database'] is True
        assert c.get('/api/v1/whoami').status_code==200
        assert c.get('/api/v1/wallets/').status_code==401
        assert c.post('/api/v1/auth/register',json={}).status_code==400
        email=f'test-{uuid.uuid4().hex}@demo.test'; password='DemoPass123'
        r=c.post('/api/v1/auth/register',json=dict(name='Test Customer',email=email,password=password,phone='0300-0000000'))
        assert r.status_code==201, r.text
        code=r.json()['data']['demo_wallet_code']
        r=c.post('/api/v1/auth/login',json=dict(email=email,password=password)); assert r.status_code==200
        assert 'httponly' in r.headers['set-cookie'].lower() and 'samesite=strict' in r.headers['set-cookie'].lower()
        assert c.get('/api/v1/inventory/').status_code==403
        assert c.get('/api/v1/auth/profile').json()['data']['phone']=='0300-0000000'
        assert c.post('/api/v1/wallets/connect',json={'demo_wallet_code':code}).status_code==200
        coins=c.get('/api/v1/crypto/').json()['data']; ids={x['symbol']:x['crypto_id'] for x in coins}
        assert c.post('/api/v1/transactions/deposit',json=dict(crypto_id=ids['USDT'],amount='100')).status_code==201
        assert c.post('/api/v1/transactions/buy',json=dict(from_crypto_id=ids['USDT'],to_crypto_id=ids['BTC'],amount='60')).status_code==201
        assert c.post('/api/v1/transactions/withdraw',json=dict(crypto_id=ids['USDT'],amount='10')).status_code==201
        assert c.post('/api/v1/auth/logout').status_code==200
        assert c.get('/api/v1/auth/me').status_code==401
        assert c.post('/api/v1/auth/login',json=dict(email='admin@demo.test',password='demo123')).status_code==200
        assert c.get('/api/v1/inventory/audit-logs').status_code==200
