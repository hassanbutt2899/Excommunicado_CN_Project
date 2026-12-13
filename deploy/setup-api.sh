#!/usr/bin/env bash
set -euo pipefail
# Run as root on a fresh Ubuntu 24.04 VM2, from the copied project root.
[[ $(id -u) == 0 ]] || { echo 'Run with sudo'; exit 1; }
ip -4 addr | grep -q '192.168.9.20/24' || { echo 'Configure VM2 static IP first'; exit 1; }
[[ ! -e /opt/excommunicado/.env ]] || { echo 'Existing deployment detected; refusing to overwrite'; exit 1; }
apt-get update
apt-get install -y python3.12-venv postgresql-16 postgresql-client-16
id exchangeapp >/dev/null 2>&1 || useradd --system --home /opt/excommunicado --shell /usr/sbin/nologin exchangeapp
install -d /opt/excommunicado
cp -r backend deploy requirements.txt /opt/excommunicado/
cd /opt/excommunicado
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
systemctl enable --now postgresql
runuser -u postgres -- psql -v ON_ERROR_STOP=1 -c "ALTER SYSTEM SET listen_addresses = 'localhost'" -c "ALTER SYSTEM SET password_encryption = 'scram-sha-256'"
systemctl restart postgresql
password=$(.venv/bin/python -c 'import secrets; print(secrets.token_hex(24))')
runuser -u postgres -- psql -v ON_ERROR_STOP=1 -c "CREATE ROLE exchange LOGIN PASSWORD '$password'" -c 'CREATE DATABASE excommunicado OWNER exchange'
hba=$(runuser -u postgres -- psql -Atc 'SHOW hba_file')
cp "$hba" "$hba.phase2-backup"
{ printf 'host excommunicado exchange 127.0.0.1/32 scram-sha-256\nhost all exchange 0.0.0.0/0 reject\nhost all exchange ::/0 reject\nlocal all exchange reject\n'; cat "$hba.phase2-backup"; } > "$hba"
systemctl reload postgresql
umask 077
cat > .env <<ENV
DATABASE_URL=postgresql+psycopg2://exchange:$password@127.0.0.1:5432/excommunicado
FERNET_KEY=$(.venv/bin/python -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())')
JWT_SECRET=$(.venv/bin/python -c 'import secrets; print(secrets.token_hex(32))')
SERVER_IP=192.168.9.20
LAB_PROXY_IP=192.168.9.10
COOKIE_SECURE=false
SIMULATE_MARKET=true
ENV
chown -R exchangeapp:exchangeapp /opt/excommunicado
runuser -u exchangeapp -- .venv/bin/python -m backend.database.seed_data
install -m 644 deploy/excommunicado.service /etc/systemd/system/excommunicado.service
systemctl daemon-reload
systemctl enable --now excommunicado
systemctl status excommunicado --no-pager
