#!/usr/bin/env bash
# Sunucuyu çoklu site sistemine (Coolify) çevirir. GitHub Actions'tan root olarak çalışır.
#  1) Eski Atilla kurulumunu TAMAMEN kaldırır (uygulama, vitrin, MongoDB + verisi, Caddy, cron, loglar).
#  2) Coolify'ı (ücretsiz, açık kaynak) resmi betikle kurar; yönetici hesabını önceden oluşturur.
# Sırlar log'a yazılmaz. Tekrar çalıştırılabilir.
set -uo pipefail
ENVF="${1:?bootstrap env dosyası}"
# shellcheck disable=SC1090
. "$ENVF"
shred -u "$ENVF" 2>/dev/null || rm -f "$ENVF"

echo "▶ Sunucu kaynakları"
echo "  CPU: $(nproc) çekirdek | RAM: $(free -m | awk '/^Mem:/{print $2}') MB | Swap: $(free -m | awk '/^Swap:/{print $2}') MB"
df -h / | awk 'NR==2{print "  Disk: toplam "$2", boş "$4}'
. /etc/os-release; echo "  Sistem: $PRETTY_NAME"

echo "▶ 1/3 Eski Atilla kurulumu kaldırılıyor"
for s in atilla-api caddy mongod; do
  systemctl disable --now "$s" >/dev/null 2>&1 || true
done
rm -f /etc/systemd/system/atilla-api.service
rm -rf /opt/atilla /var/www/atilla /var/backups/atilla /var/log/atilla-*.log /run/atilla-xml.lock \
       /etc/cron.daily/atilla-backup /etc/cron.weekly/atilla-restore-test /etc/cron.d/atilla-xml-import \
       /usr/local/bin/atilla-backup /usr/local/bin/atilla-restore-test /var/lib/atilla-bootstrap-done
export DEBIAN_FRONTEND=noninteractive
apt-get purge -y -qq 'mongodb-org*' caddy >/dev/null 2>&1 || true
apt-get autoremove -y -qq >/dev/null 2>&1 || true
rm -rf /var/lib/mongodb /var/log/mongodb /etc/mongod.conf /etc/caddy /var/lib/caddy
rm -f /etc/apt/sources.list.d/mongodb-org*.list /etc/apt/sources.list.d/caddy.list \
      /usr/share/keyrings/mongodb.gpg /usr/share/keyrings/caddy.gpg
systemctl daemon-reload
echo "  ✔ Atilla, veritabanı ve web sunucusu kaldırıldı."

echo "▶ 2/3 Coolify kuruluyor (birkaç dakika sürer)"
ufw allow OpenSSH >/dev/null 2>&1 || true
for p in 80 443 8000 6001 6002; do ufw allow "$p" >/dev/null 2>&1 || true; done
curl -fsSL https://cdn.coollabs.io/coolify/install.sh -o /root/coolify-install.sh
env ROOT_USERNAME="${ADMIN_USERNAME:-yonetici}" ROOT_USER_EMAIL="${ADMIN_EMAIL:-}" ROOT_USER_PASSWORD="${ADMIN_PASSWORD:-}" \
  bash /root/coolify-install.sh 2>&1 | grep -viE 'password|secret|token|key=' | tail -n 40
rc=${PIPESTATUS[0]}
rm -f /root/coolify-install.sh

echo "▶ 3/3 Kontrol"
ok=0
for i in $(seq 1 60); do
  code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8000 || true)
  if [ "$code" = "200" ] || [ "$code" = "302" ]; then ok=1; break; fi
  sleep 5
done
docker ps --format '  {{.Names}}: {{.Status}}' 2>/dev/null | grep -i coolify || true
users=$(docker exec coolify-db psql -U coolify -d coolify -tAc "select count(*) from users" 2>/dev/null | tr -d ' ' || echo "?")
echo "  Coolify kullanıcı sayısı: ${users:-?}"
if [ "$ok" = 1 ]; then
  echo "✔ Coolify ayakta: http://$(curl -s4 https://ifconfig.me 2>/dev/null || hostname -I | awk '{print $1}'):8000"
  if [ "${users:-0}" = "0" ]; then
    echo "!! UYARI: Yönetici hesabı otomatik oluşturulamadı (şifre kuralı: en az 8 karakter, büyük+küçük harf, rakam, sembol)."
    echo "!! Panel adresine HEMEN girip ilk hesabı siz oluşturun — ilk kayıt olan yönetici olur."
  fi
else
  echo "✘ Coolify 8000 portunda yanıt vermedi (kurulum çıkış kodu: $rc)."
  exit 1
fi
