# Excommunicado — Phase 1

University lab cryptocurrency exchange simulator. No real keys, coins, blockchain or payments. Python 3.12, FastAPI, PostgreSQL 16, SQLAlchemy, psycopg2, PyJWT, bcrypt, Fernet. Both students' modules are integrated in this package. No frontend is required for Phase 1.

## Setup on Ubuntu / WSL
Install Python 3.12, PostgreSQL 16 and its client, then start PostgreSQL. Configure `listen_addresses = '127.0.0.1'` in PostgreSQL and restart it. Keep 5432 inaccessible from the LAN. Create a database and login from `sudo -u postgres psql` (use your own password):

```sql
CREATE ROLE exchange LOGIN PASSWORD 'replace_password';
CREATE DATABASE excommunicado OWNER exchange;
```

From the repository root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())'
python -c 'import secrets; print(secrets.token_hex(32))'
```

Set DATABASE_URL, FERNET_KEY, JWT_SECRET and SERVER_IP in `.env`. SERVER_IP is the host LAN address visible to the clients. Keep COOKIE_SECURE=false for the local HTTP lab. Do not commit `.env`. If the database password contains URL-special characters, percent-encode them in DATABASE_URL. Keep the same Fernet key after seeding.

```bash
python -m backend.database.seed_data
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --no-proxy-headers
```

Run seed once on an empty database. It creates 13 tables and executes `data_entry.sql` using psql; the database owner needs permission to install pgcrypto. Open `http://127.0.0.1:8000/docs`. Run one Uvicorn worker while the market simulator is enabled. Set SIMULATE_MARKET=false for stable test prices.

## Demo accounts
All nine accounts use `demo123`, for private lab use only. Customers: user, sara, hamza, ayesha, bilal @demo.test. Employees: employee, employee2, employee3 @demo.test. Admin: admin@demo.test. New passwords require at least 8 characters, one letter and one digit, at most 72 UTF-8 bytes.

## API demonstration
Login via POST /api/v1/auth/login, then use the cookie on protected endpoints. Swagger UI can retain the cookie in the same browser. For curl:

```bash
curl -i -c cookies.txt -H 'Content-Type: application/json' -d '{"email":"user@demo.test","password":"demo123"}' http://127.0.0.1:8000/api/v1/auth/login
curl -b cookies.txt http://127.0.0.1:8000/api/v1/auth/me
curl -b cookies.txt http://127.0.0.1:8000/api/v1/wallets/
```

Use the returned demo_wallet_code to POST /api/v1/wallets/connect. Use GET /api/v1/crypto/ to find coin IDs. POST /api/v1/transactions/deposit or /withdraw with crypto_id and amount. POST /api/v1/transactions/buy or /convert with from_crypto_id, to_crypto_id and amount. Buy spends simulated USDT. Prices and amounts are decimal values; all movements are recorded atomically. GET /api/v1/transactions/ shows own history for customers and all history for staff. GET/PATCH /api/v1/auth/profile demonstrates encryption/decryption.

Employees can create/deactivate customers and read transactions, not trade or freeze. Admin can manage customers/employees, prices, coin listings and inventory, view /api/v1/inventory/customer-balances and /api/v1/inventory/audit-logs, and freeze/release balances via /api/v1/freezes/{balance_id} and /release. Account removal is soft deactivation; coin removal is soft disabling. Staff do not trade on behalf of customers. New customers receive one unique dummy wallet with random balances and zero exchange balances; staff do not receive customer wallets.

## Tests and networking
```bash
python -m pytest -q
# On a disposable seeded PostgreSQL database only (adds a test customer):
RUN_PG_INTEGRATION=1 SIMULATE_MARKET=false python -m pytest -q tests/test_api_integration.py
```

Use both laptops on the same Wi-Fi. On A, first `python -m sockets.server --host 127.0.0.1 --server-ip <A_LAN_IP>`. Test from A using `python -m sockets.client 127.0.0.1 --hold 20`; from B use A's LAN IP (must fail). Stop server, bind to `0.0.0.0`, and test both A and B using A's LAN IP. Expected labels: LOCAL, refused, LOCAL, REMOTE. Run `ss -tnp` during a connection. Compare /api/v1/whoami from A and B, check port 5432 refusal from B, and stop/restart PostgreSQL to show health false/true. WSL NAT or firewall may affect peer IP; use a networking configuration that preserves LAN peer addresses, approved by instructor. Do not expose 5432.

## Ownership and verification
Student A owns database and crypto modules; Student B owns auth, user administration, security and sockets; shared main, schemas and configuration. Integration includes common error handling, JWT middleware, staff permissions, inventory adjustment and audit viewing. Local isolated tests passed; bcrypt and live PostgreSQL integration were not executable in the packaging environment. Verify all teacher-required tests, screenshots, Git commits and report on the two laptops before submission. Do not treat this package as evidence of tests not performed.
