#!/usr/bin/env bash
# Sunucuda (root): bir alan adı için HestiaCP mail alanı açar (DKIM ile), mail/webmail SSL alır,
# panel adresinin SSL'ini alır ve Cloudflare'e girilecek DNS kayıtlarını yazar (yalnız açık anahtarlar).
# Kullanım: bash hestia_mail_domain.sh <hestia-kullanıcısı> <alan-adı>
set -uo pipefail
U="${1:?kullanıcı}"; D="${2:?alan adı}"
export PATH="/usr/local/hestia/bin:$PATH"
IP=$(curl -s -4 https://ifconfig.me)
HOST=$(hostname -f)

echo "▶ Panel SSL ($HOST)"
v-add-letsencrypt-host >/dev/null 2>&1 && echo "✔ Panel SSL alındı" || echo "!! Panel SSL alınamadı (DNS'i kontrol edin)"

if ! v-list-mail-domain "$U" "$D" >/dev/null 2>&1; then
  v-add-mail-domain "$U" "$D" yes yes yes >/dev/null && echo "✔ Mail alanı açıldı: $D (DKIM açık)"
else
  echo "✔ Mail alanı zaten var: $D"
fi

echo "▶ mail.$D / webmail.$D SSL"
v-add-letsencrypt-domain "$U" "$D" "" yes >/dev/null 2>&1 && echo "✔ Mail SSL alındı" || echo "!! Mail SSL alınamadı"

echo "== Cloudflare DNS kayıtları ($D) =="
echo "MX   @                 mail.$D  (öncelik 10)"
echo "TXT  @                 v=spf1 a mx ip4:$IP -all"
echo "DKIM (ham çıktı):"; v-list-mail-domain-dkim-dns "$U" "$D" plain 2>/dev/null
echo "TXT  _dmarc            v=DMARC1; p=quarantine; pct=100"
echo "== Hizmetler =="
for s in exim4 dovecot; do printf '%s: %s\n' "$s" "$(systemctl is-active $s)"; done
free -m | awk '/^Mem:/{print "RAM: "$3"/"$2" MB"}'
