#!/usr/bin/env bash
# Sunucuyu Coolify'dan HestiaCP'ye (ücretsiz; web + PHP + MariaDB + mail + webmail paneli) geçirir.
# GitHub Actions'tan root olarak, arka planda çalışır. Bitince /root/hestia-setup.done içine çıkış kodunu yazar.
#  1) /data/sites ve /data/coolify'ı /root/yedek/<tarih>/ altına yedekler
#  2) Coolify + Docker'ı tamamen kaldırır
#  3) HestiaCP'yi kurar (ClamAV/SpamAssassin kapalı: 2 GB RAM'e sığsın)
# Sırlar log'a yazılmaz.
set -uo pipefail
ENVF="${1:?bootstrap env dosyası}"
# shellcheck disable=SC1090
. "$ENVF"
shred -u "$ENVF" 2>/dev/null || rm -f "$ENVF"
DONE=/root/hestia-setup.done
rm -f "$DONE"
trap 'echo $? > "$DONE"' EXIT
HOST="${PANEL_HOST:-panel.dolphinotel.com}"
PUSER="${PANEL_USER:-yonetici}"
export DEBIAN_FRONTEND=noninteractive

if [ -d /usr/local/hestia ]; then
  echo "▶ HestiaCP zaten kurulu; kurulum atlanıyor"; exit 0
fi

echo "▶ 1/3 Yedek alınıyor"
B="/root/yedek/$(date +%F-%H%M)"; mkdir -p "$B"; chmod 700 /root/yedek
[ -d /data/sites ]   && tar -czf "$B/sites.tgz" -C /data sites
[ -d /data/coolify ] && tar -czf "$B/coolify-data.tgz" -C /data coolify
ls -la "$B" | awk 'NR>1{print "  "$5"\t"$9}'

echo "▶ 2/3 Coolify ve Docker kaldırılıyor"
if command -v docker >/dev/null 2>&1; then
  docker ps -aq | xargs -r docker rm -f >/dev/null 2>&1
  docker system prune -af --volumes >/dev/null 2>&1
fi
systemctl disable --now docker.socket docker containerd >/dev/null 2>&1 || true
apt-get purge -y -qq docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin \
  docker-ce-rootless-extras docker.io >/dev/null 2>&1 || true
rm -rf /data/coolify /data/sites /var/lib/docker /var/lib/containerd /etc/docker
rm -f /etc/apt/sources.list.d/docker.list /etc/apt/keyrings/docker.*
# Docker'ın bıraktığı güvenlik duvarı kurallarını temizle (Hestia kendi kurallarını yazar)
iptables -P INPUT ACCEPT; iptables -P FORWARD ACCEPT; iptables -P OUTPUT ACCEPT
for t in filter nat mangle; do iptables -t "$t" -F; iptables -t "$t" -X; done
# Hestia'nın "temiz sunucu" kontrolüne takılan paketler
apt-get purge -y -qq ufw apache2 nginx exim4 postfix mariadb-server >/dev/null 2>&1 || true
apt-get autoremove -y -qq >/dev/null 2>&1 || true
echo "  RAM: $(free -m | awk '/^Mem:/{print $3"/"$2" MB"}') | Disk boş: $(df -h / | awk 'NR==2{print $4}')"

echo "▶ 3/3 HestiaCP kuruluyor (15-25 dk)"
hostnamectl set-hostname "$HOST"
grep -q " $HOST" /etc/hosts || echo "127.0.1.1 $HOST" >> /etc/hosts
wget -q https://raw.githubusercontent.com/hestiacp/hestiacp/release/install/hst-install.sh -O /root/hst-install.sh
bash /root/hst-install.sh \
  --apache yes --phpfpm yes --multiphp no --vsftpd no --proftpd no --named no \
  --mysql yes --postgresql no --exim yes --dovecot yes --sieve no \
  --clamav no --spamassassin no --iptables yes --fail2ban yes --quota no --api yes \
  --port 8083 --lang tr --hostname "$HOST" --email "$ADMIN_EMAIL" \
  --username "$PUSER" --password "$ADMIN_PASSWORD" --interactive no --force \
  > /root/hestia-install.log 2>&1
rc=$?
# Kurulum log'unda şifre geçer: yalnız şifresiz son satırlar
grep -viE 'pass|şifre|sifre' /root/hestia-install.log | tail -15 | sed 's/^/  /'
chmod 600 /root/hestia-install.log
if [ $rc -ne 0 ] || [ ! -x /usr/local/hestia/bin/v-list-sys-info ]; then
  echo "!! HestiaCP kurulumu başarısız (kod $rc)"; exit 1
fi
echo "✔ HestiaCP kuruldu: https://$HOST:8083  (kullanıcı: $PUSER)"
