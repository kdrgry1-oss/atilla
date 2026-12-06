#!/usr/bin/env bash
# Sunucuda (root) çalışır: /tmp/site-<ad>.tgz paketini HestiaCP'de <ad> kullanıcısının web alanına açar.
# İlk seferde Hestia kullanıcısını ve web alanını (www + önizleme takma adıyla) oluşturur, Let's Encrypt SSL alır.
# Panelden yapılan değişiklikler (ör. eklenen dosyalar) public_html dışında korunur.
# Kullanım: bash site_deploy.sh <ad>
set -euo pipefail
NAME="${1:?site adı}"
PKG="/tmp/site-$NAME.tgz"
export PATH="/usr/local/hestia/bin:$PATH"
[ -x /usr/local/hestia/bin/v-add-web-domain ] || { echo "!! HestiaCP kurulu değil"; exit 1; }

TMP=$(mktemp -d); trap 'rm -rf "$TMP" "$PKG"' EXIT
tar -xzf "$PKG" -C "$TMP"
read -r DOMAIN ALIASES PREVIEW < <(python3 - "$TMP/site.json" <<'PY'
import json, sys
c = json.load(open(sys.argv[1]))
d = c.get("domains", [])
print(d[0] if d else "-", ",".join(d[1:]) or "-", c.get("preview_host") or "-")
PY
)
[ "$DOMAIN" = "-" ] && { echo "!! site.json'da alan adı yok"; exit 1; }

# Hestia kullanıcısı: site adından (harf/rakam, en çok 16)
U=$(echo "$NAME" | tr -cd 'a-z0-9' | cut -c1-16)
ADMIN_USER=$(grep -l "^ROLE='admin'" /usr/local/hestia/data/users/*/user.conf | head -1 | xargs dirname | xargs basename)
EMAIL=$(sed -n "s/^CONTACT='\(.*\)'/\1/p" "/usr/local/hestia/data/users/$ADMIN_USER/user.conf")
if ! v-list-user "$U" >/dev/null 2>&1; then
  v-add-user "$U" "$(openssl rand -base64 24)" "$EMAIL" default >/dev/null
  echo "▶ Hestia kullanıcısı açıldı: $U (panelden '$ADMIN_USER' ile yönetilir)"
fi
if ! v-list-web-domain "$U" "$DOMAIN" >/dev/null 2>&1; then
  v-add-web-domain "$U" "$DOMAIN" >/dev/null   # www.<alan> takma adını kendisi ekler
  echo "▶ Web alanı açıldı: $DOMAIN"
fi
ALL="$DOMAIN"
for a in ${ALIASES//,/ } ${PREVIEW}; do
  [ "$a" = "-" ] && continue
  ALL="$ALL $a"
  v-list-web-domain "$U" "$DOMAIN" plain | grep -qw "$a" || v-add-web-domain-alias "$U" "$DOMAIN" "$a" no >/dev/null 2>&1 || true
done

DOCROOT="/home/$U/web/$DOMAIN/public_html"
rsync -a --delete "$TMP/html/" "$DOCROOT/"
chown -R "$U:$U" "$DOCROOT"
echo "✔ Dosyalar yüklendi: $DOCROOT ($(find "$DOCROOT" -type f | wc -l) dosya)"

# SSL: yoksa al. Önce tüm adlarla, olmazsa yalnız çözülebilen adlarla.
SSL=$(v-list-web-domain "$U" "$DOMAIN" json | python3 -c "import json,sys;d=json.load(sys.stdin);print(list(d.values())[0].get('SSL','no'))")
if [ "$SSL" != "yes" ]; then
  ok=""
  for h in $ALL; do
    ip=$(getent ahostsv4 "$h" | awk 'NR==1{print $1}')
    [ "$ip" = "$(curl -s -4 https://ifconfig.me)" ] && ok="$ok $h"
  done
  echo "▶ SSL için çözülen adlar:${ok:- yok}"
  if [ -n "$ok" ]; then
    main=$(echo $ok | awk '{print $1}'); rest=$(echo $ok | cut -s -d' ' -f2- | tr ' ' ',')
    if [ "$main" = "$DOMAIN" ]; then
      v-add-letsencrypt-domain "$U" "$DOMAIN" "$rest" >/dev/null 2>&1 && v-add-web-domain-ssl-force "$U" "$DOMAIN" >/dev/null 2>&1 \
        && echo "✔ SSL alındı ($ok)" || echo "!! SSL alınamadı; DNS yayılınca tekrar çalıştırın"
    else
      echo "!! $DOMAIN henüz bu sunucuya çözülmüyor; SSL DNS yayılınca alınacak (iş akışını tekrar çalıştırın)"
    fi
  fi
else
  echo "✔ SSL zaten var"
fi
echo "✔ $NAME yayında: https://$DOMAIN  (önizleme: http://$PREVIEW)"
