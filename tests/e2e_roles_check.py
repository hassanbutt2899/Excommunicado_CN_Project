"""Role, authorization, wallet and password checks through the Vite proxy.

Run with backend and frontend running:  python tests/e2e_roles_check.py
Uses the seeded demo staff logins from backend/database/data_entry.sql and
creates its own test customer and test employee. It freezes and releases one
balance of that test customer, and leaves both test accounts deactivated.
"""
import re
import secrets
import sys
import time
from pathlib import Path

import httpx

BASE = 'http://localhost:5173/api/v1'
SEED = Path(__file__).resolve().parent.parent / 'backend' / 'database' / 'data_entry.sql'
results = []


def check(name, condition, detail=''):
    results.append(bool(condition))
    print(f"{'PASS' if condition else 'FAIL'}  {name} {detail}")


def client():
    return httpx.Client(base_url=BASE, timeout=30)


def login(email, password, portal):
    c = client()
    r = c.post('/auth/login', json={'email': email, 'password': password})
    return c, r


def new_password():
    return 'Aa1' + secrets.token_urlsafe(12)


def main():
    seed_password = re.search(r"'admin@demo\.test', crypt\('([^']+)'", SEED.read_text()).group(1)
    stamp = int(time.time())
    cust_email, emp_email = f'phase2.role.c{stamp}@demo.test', f'phase2.role.e{stamp}@demo.test'
    cust_password, emp_password = new_password(), new_password()
    person = {'name': 'Phase2 Role Check', 'phone': '+92 300 0000000'}

    anon = client()
    for role in ('admin', 'employee'):
        r = anon.post('/auth/register', json={**person, 'email': f'x{stamp}{role}@demo.test', 'password': cust_password, 'role': role})
        check(f'Public registration cannot create {role}', r.status_code == 400, f'(HTTP {r.status_code})')
    r = anon.post('/auth/register', json={**person, 'email': cust_email, 'password': cust_password})
    check('Customer registration', r.status_code == 201)

    # --- portals
    admin, r = login('admin@demo.test', seed_password, 'admin')
    check('Administrator portal login', r.status_code == 200 and admin.get('/auth/me').json()['data']['role'] == 'admin')
    staff, r = login('employee@demo.test', seed_password, 'employee')
    check('Employee portal login (seeded)', r.status_code == 200 and staff.get('/auth/me').json()['data']['role'] == 'employee')
    cust, r = login(cust_email, cust_password, 'customer')
    check('Customer portal login', r.status_code == 200 and cust.get('/auth/me').json()['data']['role'] == 'user')

    # --- employee creation and authorization matrix
    r = admin.post('/admin/users/', json={**person, 'email': emp_email, 'password': emp_password, 'role': 'employee'})
    check('Admin creates an employee', r.status_code == 201)
    emp_id = r.json()['data']['user_id']
    emp, r = login(emp_email, emp_password, 'employee')
    check('New employee can sign in', r.status_code == 200)

    matrix = [('get', '/inventory/', None), ('get', '/inventory/audit-logs', None), ('get', '/inventory/customer-balances', None),
              ('get', '/freezes/', None), ('patch', '/inventory/1', {'amount': '1'}), ('post', '/crypto/1/prices', {'price': '1'})]
    for name, c, expected in (('anonymous', anon, 401), ('customer', cust, 403), ('employee', emp, 403)):
        codes = {c.request(m.upper(), p, json=b).status_code for m, p, b in matrix}
        check(f'{name} blocked from all admin endpoints', codes == {expected}, str(codes))
    check('Customer blocked from staff user list', cust.get('/admin/users/').status_code == 403)
    r = emp.post('/admin/users/', json={**person, 'email': f'y{stamp}@demo.test', 'password': emp_password, 'role': 'employee'})
    check('Employee cannot create staff', r.status_code == 403)
    listed = emp.get('/admin/users/').json()['data']
    check('Employee sees customers only', listed and {p['role'] for p in listed} == {'user'})
    check('Employee cannot use customer wallet', emp.get('/wallets/').status_code == 403)
    check('Admin cannot use customer wallet', admin.get('/wallets/').status_code == 403)

    # --- data each dashboard loads
    for name, c, paths in (('Employee', emp, ['/admin/users/', '/transactions/']),
                           ('Admin', admin, ['/admin/users/', '/crypto/', '/transactions/', '/freezes/', '/inventory/', '/inventory/audit-logs', '/inventory/customer-balances'])):
        codes = [c.get(p).status_code for p in paths]
        check(f'{name} dashboard data', set(codes) == {200}, str(codes))

    # --- wallet
    w = cust.get('/wallets/').json()['data']
    check('Wallet retrieval', w['is_connected'] is False and w['demo_wallet_code'].startswith('DEMO-'))
    r = cust.post('/wallets/connect', json={'demo_wallet_code': 'DEMO-SEED-1'})
    check("Cannot connect another customer's address", r.status_code == 404)
    r = cust.post('/wallets/connect', json={'demo_wallet_code': w['demo_wallet_code']})
    check('Connect own wallet', r.status_code == 200 and cust.get('/wallets/').json()['data']['is_connected'])
    check('External balances readable', cust.get('/wallets/external/balances').status_code == 200)
    cust.patch('/wallets/disconnect')
    check('Disconnect', cust.get('/wallets/').json()['data']['is_connected'] is False)
    check('Reconnect', cust.post('/wallets/connect', json={'demo_wallet_code': w['demo_wallet_code']}).status_code == 200)

    # --- freeze and release on the test customer only
    usdt = next(c['crypto_id'] for c in cust.get('/crypto/').json()['data'] if c['symbol'] == 'USDT')
    bal = next(b for b in cust.get('/wallets/exchange/balances').json()['data'] if b['crypto_id'] == usdt)
    check('Admin freezes a balance', admin.post(f"/freezes/{bal['balance_id']}", json={'reason': 'role check'}).status_code == 201)
    r = cust.post('/transactions/deposit', json={'crypto_id': usdt, 'amount': '1'})
    check('Frozen balance blocks deposit', r.status_code == 403)
    check('Admin releases it', admin.patch(f"/freezes/{bal['balance_id']}/release").status_code == 200)
    check('Deposit works again', cust.post('/transactions/deposit', json={'crypto_id': usdt, 'amount': '1'}).status_code == 201)

    # --- profile, session, password
    for name, c in (('customer', cust), ('employee', emp), ('administrator', admin)):
        check(f'Settings data for {name}', c.get('/auth/profile').status_code == 200)
    for name, c, email, old, portal in (('customer', cust, cust_email, cust_password, 'customer'),
                                        ('employee', emp, emp_email, emp_password, 'employee')):
        fresh = new_password()
        r = c.patch('/auth/password', json={'old_password': old, 'new_password': fresh})
        check(f'{name} password change', r.status_code == 200 and c.get('/auth/me').status_code == 401)
        check(f'{name} old password rejected', login(email, old, portal)[1].status_code == 401)
        check(f'{name} new password accepted', login(email, fresh, portal)[1].status_code == 200)
    # The seeded admin password is left untouched; only the rejection path is exercised.
    r = admin.patch('/auth/password', json={'old_password': 'wrong-password', 'new_password': new_password()})
    check('Admin password change rejects a wrong current password', r.status_code == 400)

    # --- logout for each role
    cust_id = None
    for p in admin.get('/admin/users/').json()['data']:
        if p['email'] == cust_email:
            cust_id = p['user_id']
    for name, email, password, portal in (('administrator', 'admin@demo.test', seed_password, 'admin'),
                                          ('employee', 'employee@demo.test', seed_password, 'employee')):
        c, _ = login(email, password, portal)
        token = c.cookies.get('token')
        r = c.post('/auth/logout')
        replay = httpx.get(BASE + '/auth/me', headers={'Cookie': f'token={token}'})
        check(f'{name} logout clears cookie and revokes session', r.status_code == 200 and not c.cookies.get('token') and replay.status_code == 401)

    # --- clean up the test accounts
    live, _ = login('employee@demo.test', seed_password, 'employee')
    check('Employee deactivates the test customer', live.patch(f'/admin/users/{cust_id}/status', json={'status': 'inactive'}).status_code == 200)
    check('Deactivated customer cannot sign in', login(cust_email, cust_password, 'customer')[1].status_code in (401, 403))
    check('Admin deactivates the test employee', admin.patch(f'/admin/users/{emp_id}/status', json={'status': 'inactive'}).status_code == 200)
    live.post('/auth/logout')
    admin.post('/auth/logout')

    print(f'\n{sum(results)}/{len(results)} checks passed')
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(main())
