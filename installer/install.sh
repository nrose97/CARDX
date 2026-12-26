#!/usr/bin/env bash
set -euo pipefail

if [[ $EUID -ne 0 ]]; then
  echo "Run with sudo: sudo bash installer/install.sh"
  exit 1
fi

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# Create the service group explicitly before the account.
getent group cardx >/dev/null || groupadd --system cardx
if ! id cardx >/dev/null 2>&1; then
  useradd --system --gid cardx --home-dir /var/lib/cardx --create-home --shell /usr/sbin/nologin cardx
fi

install -d -o cardx -g cardx -m 0750 /var/lib/cardx /srv/cardx-storage
install -d -o root -g root -m 0755 /mnt/cardx-media /opt/cardx /etc/cardx /usr/local/lib/cardx
cp -a "$ROOT/backend" /opt/cardx/
python3 -m venv /opt/cardx/venv
/opt/cardx/venv/bin/pip install --upgrade pip
/opt/cardx/venv/bin/pip install -r /opt/cardx/backend/requirements.txt
chown -R root:root /opt/cardx

install -m 0755 "$ROOT/services/cardx-mount" /usr/local/lib/cardx/cardx-mount
install -m 0644 "$ROOT/services/99-cardx.rules" /etc/udev/rules.d/99-cardx.rules
install -m 0644 "$ROOT/services/cardx-api.service" /etc/systemd/system/cardx-api.service

if [[ ! -f /etc/cardx/cardx.env ]]; then
  install -m 0600 "$ROOT/config/.env.example" /etc/cardx/cardx.env
  sed -i 's|^CARDX_MEDIA_ROOT=.*|CARDX_MEDIA_ROOT=/mnt/cardx-media|' /etc/cardx/cardx.env
  sed -i 's|^CARDX_STORAGE_ROOT=.*|CARDX_STORAGE_ROOT=/srv/cardx-storage|' /etc/cardx/cardx.env
  sed -i 's|^CARDX_DATABASE_PATH=.*|CARDX_DATABASE_PATH=/var/lib/cardx/cardx.db|' /etc/cardx/cardx.env
fi
chown root:cardx /etc/cardx/cardx.env
chmod 0640 /etc/cardx/cardx.env

systemctl daemon-reload
udevadm control --reload-rules
systemctl enable cardx-api
if mountpoint -q /srv/cardx-storage; then
  systemctl restart cardx-api
  echo "CARDX API installed and started on localhost:8081."
else
  echo "CARDX installed, but API was not started: /srv/cardx-storage is not a mounted SSD."
  echo "Mount and verify the external SSD at /srv/cardx-storage, then run: sudo systemctl start cardx-api"
fi
echo "Configure NAS credentials in /etc/cardx/cardx.env. API remains localhost-only."
