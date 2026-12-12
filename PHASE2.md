# Excommunicado Phase 2 — BSAI25009 / BSAI25021

## 1. Local test (existing project root in Ubuntu WSL)
Back up your original project. Copy the new frontend and deploy folders, updated requirements and backend/routes/whoami.py into it, preserving your existing .env and database. Do not reseed an existing database. Set COOKIE_SECURE=false in .env. Start PostgreSQL, activate your existing virtual environment, install requirements, and start the backend:

```bash
sudo service postgresql start
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --no-proxy-headers
```
In a second Ubuntu terminal in the project root (Node.js 20.19+ or 22 LTS recommended):
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. Register a test account (password at least 8 characters, letters and digits), login, connect demo wallet, deposit an available asset, then convert a small deposited amount into a different asset. Verify records. Change password and sign in again. Existing private demo account user@demo.test / demo123 also works if seeded. Never use real money or credentials. In frontend run `npm run build`.

## 2. VirtualBox on Windows
Create host-only network 192.168.9.1/24 with DHCP disabled. Create two Ubuntu Server 24.04 VMs (no desktop), each NAT adapter 1 and same host-only adapter 2. Suggested per VM: 2 GB RAM, 2 vCPU, 20 GB dynamic disk, subject to host capacity. Install OpenSSH during Ubuntu installation. Set hostnames bsai25009-web and bsai25009-api respectively. On each VM run `ip -br link` to identify adapter 2; templates assume enp0s8, edit if different. Keep NAT DHCP configuration. Copy matching deploy/netplan-web.yaml or netplan-api.yaml to /etc/netplan/60-lab.yaml, chmod 600, sudo netplan try, then sudo netplan apply. Ensure no conflicting existing definition of adapter 2. No gateway on adapter 2. Check `ip addr`, `ip route`. Ping both ways.

## 3. VM2 (192.168.9.20)
From Windows PowerShell in extracted project root, substitute actual Ubuntu login for USER:
```powershell
scp -r backend deploy requirements.txt USER@192.168.9.20:~/
ssh USER@192.168.9.20
```
On VM2 from home: `sudo bash deploy/setup-api.sh`. This script is for a fresh VM/database only; it creates a new database and secrets, seeds simulated data, installs and enables the systemd service. If it fails partway, inspect the error before retrying; do not delete an existing database. `curl http://192.168.9.20:8000/api/v1/health` should report hostname and database true. `sudo ss -tulnp` should show API on .20:8000 and PostgreSQL loopback only (IPv6 loopback may also appear).

## 4. VM1 (192.168.9.10)
From Windows PowerShell in extracted project root after building frontend (replace USER):
```powershell
scp -r frontend/dist deploy/nginx-lab.conf deploy/setup-web.sh USER@192.168.9.10:~/
ssh USER@192.168.9.10
```
On VM1 from home: `sudo bash setup-web.sh`. Open http://192.168.9.10 on Windows. Test registration/login, deposit, convert, records and password change. The VM database is separate from the laptop database.

## 5. Evidence (capture actual output, hostname visible)
- Both VMs: `hostname; ip addr; ip route; ip link` for addressing table and NAT default route. Host-only gateway none. Record actual MACs.
- VM1: `ping -c 3 192.168.9.20`; VM2: `ping -c 3 192.168.9.10`; both: `ip neigh` after ping.
- VM1: `cat /etc/hosts; ping -c 3 api.lab.local`.
- Both: `sudo ss -tulnp`.
- Windows browser: login, transaction form (convert has source, destination, amount), stored records.
- Windows PowerShell: `curl.exe http://192.168.9.10/api/v1/health` and `curl.exe http://192.168.9.10/api/v1/whoami`.
- VM2: `sudo journalctl -u excommunicado -n 30 --no-pager` should show TCP peer 192.168.9.10 and X-Real-IP 192.168.9.1 for host request. Worker disables automatic proxy header rewriting; endpoint only reads X-Real-IP from designated proxy.
- VM2: `sudo reboot`; reconnect and run `systemctl is-active postgresql excommunicado`; repeat health through VM1.

## 6. Report questions
1. Network 192.168.9.0, broadcast 192.168.9.255, 254 usable addresses. Longest prefix route sends same-subnet packets directly via host-only adapter; other destinations use NAT default route.
2. Inspect actual `grep '^hosts:' /etc/nsswitch.conf` on VM1; order depends on installed modules. A files entry resolves /etc/hosts; DNS lookup occurs at the configured dns/resolve step when appropriate. DNS could replace the static mapping.
3. 127.0.0.1 is loopback only; 0.0.0.0 binds all IPv4 interfaces; specific IP binds one local address. API binds .20 for lab traffic; DB binds localhost for local backend only.
4. Nginx terminates browser TCP connection and creates another to API, so TCP peer is .10. X-Real-IP carries original host IP; X-Forwarded-For also conveys forwarding chain.
5. Relative URLs target the frontend origin. Nginx serves static files and proxies /api to VM2, so the browser needs no VM2 URL or cross-origin setup.

## Scope and verification
Phase 1 backend and sockets retained; whoami extended for proxy evidence. One Gunicorn worker avoids duplicate market simulation loops. No HTTPS/Docker until Phase 3. Actual VM installation, npm build and end-to-end tests must be performed on your laptop. No screenshots or MAC addresses fabricated. Keep .env and cookies private. Both partners should commit their own contributions to the existing Git repository.
