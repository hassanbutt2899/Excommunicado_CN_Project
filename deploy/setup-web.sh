#!/usr/bin/env bash
set -euo pipefail
# Run as root on VM1 from directory containing nginx-lab.conf and dist/.
[[ $(id -u) == 0 ]] || exit 1
[[ -f dist/index.html ]] || { echo 'Copy production dist first'; exit 1; }
ip -4 addr | grep -q '192.168.9.10/24' || { echo 'Configure VM1 static IP first'; exit 1; }
apt-get update
apt-get install -y nginx
if ! grep -Eq '^192\.168\.9\.20[[:space:]]+api\.lab\.local([[:space:]]|$)' /etc/hosts; then
  printf '\n192.168.9.20 api.lab.local\n' >> /etc/hosts
fi
install -d /var/www/app
cp -r dist/. /var/www/app/
install -m 644 nginx-lab.conf /etc/nginx/sites-available/lab
ln -sfn /etc/nginx/sites-available/lab /etc/nginx/sites-enabled/lab
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl enable --now nginx
systemctl reload nginx
