"""End-to-end check through the Vite proxy with a dedicated test account.

Run with backend and frontend running:  python tests/e2e_proxy_check.py
It creates a new test customer on every run and writes its credentials to
test-account.local.env (git-ignored). Simulated data only.
"""
import secrets
import sys
import time
from decimal import Decimal
from pathlib import Path

import httpx

BASE = 'http://localhost:5173/api/v1'
ACCOUNT_FILE = Path(__file__).resolve().parent.parent / 'test-account.local.env'
results = []


def check(name, condition, detail=''):
    results.append(bool(condition))
    print(f"{'PASS' if condition else 'FAIL'}  {name}  {detail}")
    return condition


def main():
    email = f'phase2.check.{int(time.time())}@demo.test'
    password = 'Aa1' + secrets.token_urlsafe(12)
    c = httpx.Client(base_url=BASE, timeout=30)

    def call(method, path, expect=200, **kwargs):
        r = c.request(method, path, **kwargs)
        body = r.json()
        if r.status_code != expect:
            check(f'{method} {path}', False, f'HTTP {r.status_code}: {body.get("error")}')
        return r, body.get('data', body) if isinstance(body, dict) else body

    r, health = call('GET', '/health')
    check('Health through proxy', health.get('database') is True, f'HTTP {r.status_code}')

    r, data = call('POST', '/auth/register', 201, json={
        'name': 'Phase2 Check', 'email': email, 'phone': '+92 300 0000000', 'password': password})
    check('Registration', r.status_code == 201, f'HTTP {r.status_code}')

    r, _ = call('POST', '/auth/login', json={'email': email, 'password': password})
    cookie = r.headers.get('set-cookie', '').lower()
    check('Login', r.status_code == 200, f'HTTP {r.status_code}')
    check('HttpOnly cookie, SameSite=strict, not Secure on HTTP',
          'httponly' in cookie and 'samesite=strict' in cookie and '; secure' not in cookie)

    r, me = call('GET', '/auth/me')
    check('Current user', me.get('email') == email and me.get('role') == 'user', f'HTTP {r.status_code}')

    _, coins = call('GET', '/crypto/')
    ids = {x['symbol']: x['crypto_id'] for x in coins}
    check('Cryptocurrency prices', coins and all(x['price_usd'] for x in coins), f'{len(coins)} coins')
    usdt = ids['USDT']
    other, third = [s for s in ids if s != 'USDT'][:2]
    _, prices = call('GET', f'/crypto/{ids[other]}/prices')
    check('Price history (dashboard chart)', len(prices) >= 2, f'{len(prices)} records for {other}')

    _, wallet = call('GET', '/wallets/')
    check('Wallet', wallet.get('demo_wallet_code', '').startswith('DEMO-'))
    r, _ = call('GET', '/wallets/external/balances', 400)
    check('External balances blocked until connected', r.status_code == 400)
    call('POST', '/wallets/connect', json={'demo_wallet_code': wallet['demo_wallet_code']})

    def balances():
        _, ex = call('GET', '/wallets/exchange/balances')
        _, out = call('GET', '/wallets/external/balances')
        return ({x['crypto_id']: Decimal(x['amount']) for x in ex},
                {x['crypto_id']: Decimal(x['amount']) for x in out})

    ex0, out0 = balances()
    check('Wallet balances', len(ex0) == len(out0) and len(ex0) >= len(coins))

    amount = Decimal('100')
    r, _ = call('POST', '/transactions/deposit', 201, json={'crypto_id': usdt, 'amount': str(amount)})
    ex1, out1 = balances()
    check('Deposit', ex1[usdt] - ex0[usdt] == amount and out0[usdt] - out1[usdt] == amount, f'HTTP {r.status_code}')

    r, _ = call('POST', '/transactions/withdraw', 201, json={'crypto_id': usdt, 'amount': '10'})
    ex2, out2 = balances()
    check('Withdrawal', ex1[usdt] - ex2[usdt] == 10 and out2[usdt] - out1[usdt] == 10, f'HTTP {r.status_code}')

    r, _ = call('POST', '/transactions/buy', 201, json={
        'from_crypto_id': usdt, 'to_crypto_id': ids[other], 'amount': '20'})
    ex3, _out = balances()
    check('Buy', ex2[usdt] - ex3[usdt] == 20 and ex3[ids[other]] > ex2[ids[other]], f'USDT to {other}')

    half = (ex3[ids[other]] / 2).quantize(Decimal('0.000000000001'))
    r, _ = call('POST', '/transactions/convert', 201, json={
        'from_crypto_id': ids[other], 'to_crypto_id': ids[third], 'amount': str(half)})
    ex4, _out = balances()
    check('Convert', ex3[ids[other]] - ex4[ids[other]] == half and ex4[ids[third]] > ex3[ids[third]],
          f'{other} to {third}')

    r, _ = call('POST', '/transactions/withdraw', 400, json={'crypto_id': usdt, 'amount': '999999999'})
    check('Overdraw rejected', r.status_code == 400)

    _, history = call('GET', '/transactions/')
    kinds = sorted(x['type'] for x in history)
    check('Transaction history', kinds == ['BUY', 'CONVERT', 'DEPOSIT', 'WITHDRAW'], str(kinds))

    new_password = 'Bb2' + secrets.token_urlsafe(12)
    old_token = c.cookies.get('token')
    r, _ = call('PATCH', '/auth/password', json={'old_password': password, 'new_password': new_password})
    check('Change password', r.status_code == 200)
    stale = httpx.get(BASE + '/auth/me', headers={'Cookie': f'token={old_token}'})
    check('Old session revoked after password change', stale.status_code == 401)
    r, _ = call('POST', '/auth/login', 401, json={'email': email, 'password': password})
    check('Old password rejected', r.status_code == 401)
    r, _ = call('POST', '/auth/login', json={'email': email, 'password': new_password})
    check('New password accepted', r.status_code == 200)

    token = c.cookies.get('token')
    r, _ = call('POST', '/auth/logout')
    check('Logout', r.status_code == 200 and not c.cookies.get('token'))
    after = httpx.get(BASE + '/auth/me', headers={'Cookie': f'token={token}'})
    check('Session unusable after logout', after.status_code == 401)

    ACCOUNT_FILE.write_text(f'TEST_EMAIL={email}\nTEST_PASSWORD={new_password}\n')
    print(f'\n{sum(results)}/{len(results)} checks passed')
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(main())
