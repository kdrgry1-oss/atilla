#!/usr/bin/env bash
# Sunucuda (root) çalışır: /tmp/site-<ad>.tgz paketini /data/sites/<ad> altına açar ve siteyi
# nginx konteyneriyle yayınlar. Coolify'ın Traefik yönlendiricisi alan adına göre yönlendirir, SSL alır.
# Kullanım: bash site_deploy.sh <ad>
set -euo pipefail
NAME="${1:?site adı}"
PKG="/tmp/site-$NAME.tgz"
DIR="/data/sites/$NAME"
mkdir -p "$DIR.new"
tar -xzf "$PKG" -C "$DIR.new"
rm -rf "$DIR.old"; [ -d "$DIR" ] && mv "$DIR" "$DIR.old"; mv "$DIR.new" "$DIR"; rm -rf "$DIR.old" "$PKG"

docker network inspect coolify >/dev/null 2>&1 || docker network create coolify >/dev/null

# Coolify yönlendiricisi (Traefik) çalışmıyorsa Coolify'ın standart ayarıyla başlat.
if ! docker ps --format '{{.Names}}' | grep -qx coolify-proxy; then
  echo "▶ Coolify yönlendiricisi (Traefik) başlatılıyor"
  mkdir -p /data/coolify/proxy/dynamic
  [ -f /data/coolify/proxy/docker-compose.yml ] || cat > /data/coolify/proxy/docker-compose.yml <<'YML'
name: coolify-proxy
networks:
  coolify:
    external: true
services:
  traefik:
    container_name: coolify-proxy
    image: 'traefik:v3.1'
    restart: unless-stopped
    extra_hosts:
      - 'host.docker.internal:host-gateway'
    networks:
      - coolify
    ports:
      - '80:80'
      - '443:443'
      - '443:443/udp'
    healthcheck:
      test: 'wget -qO- http://localhost:80/ping || exit 1'
      interval: 4s
      timeout: 2s
      retries: 5
    volumes:
      - '/var/run/docker.sock:/var/run/docker.sock:ro'
      - '/data/coolify/proxy:/traefik'
    command:
      - '--ping=true'
      - '--ping.entrypoint=http'
      - '--api.dashboard=true'
      - '--api.insecure=false'
      - '--entrypoints.http.address=:80'
      - '--entrypoints.https.address=:443'
      - '--entrypoints.http.http.encodequerysemicolons=true'
      - '--entryPoints.http.http2.maxConcurrentStreams=50'
      - '--entrypoints.https.http.encodequerysemicolons=true'
      - '--entryPoints.https.http2.maxConcurrentStreams=50'
      - '--entrypoints.https.http3'
      - '--providers.file.directory=/traefik/dynamic/'
      - '--providers.file.watch=true'
      - '--certificatesresolvers.letsencrypt.acme.httpchallenge=true'
      - '--certificatesresolvers.letsencrypt.acme.storage=/traefik/acme.json'
      - '--certificatesresolvers.letsencrypt.acme.httpchallenge.entrypoint=http'
      - '--providers.docker=true'
      - '--providers.docker.exposedbydefault=false'
    labels:
      - traefik.enable=true
      - coolify.managed=true
      - coolify.proxy=true
YML
  docker compose -f /data/coolify/proxy/docker-compose.yml up -d
fi

DOMAINS=$(python3 -c "import json;print(' '.join(json.load(open('$DIR/site.json')).get('domains',[])))")
PREVIEW=$(python3 -c "import json;print(json.load(open('$DIR/site.json')).get('preview_host',''))")
rule() { local r=""; for h in "$@"; do r="${r:+$r || }Host(\`$h\`)"; done; echo "$r"; }
R_MAIN=$(rule $DOMAINS)
R_PREV=$(rule $PREVIEW)
C="site-$NAME"
docker rm -f "$C" >/dev/null 2>&1 || true
args=(-d --name "$C" --restart unless-stopped --network coolify --memory 64m
  -v "$DIR/html:/usr/share/nginx/html:ro" -v "$DIR/nginx.conf:/etc/nginx/conf.d/default.conf:ro"
  -l traefik.enable=true -l traefik.docker.network=coolify
  -l "traefik.http.services.$C.loadbalancer.server.port=80"
  -l "traefik.http.middlewares.$C-https.redirectscheme.scheme=https"
  -l "traefik.http.middlewares.$C-www.redirectregex.regex=^https?://www\\.(.+)"
  -l "traefik.http.middlewares.$C-www.redirectregex.replacement=https://\${1}"
  -l "traefik.http.middlewares.$C-www.redirectregex.permanent=true")
for k in main prev; do
  if [ "$k" = main ]; then R="$R_MAIN"; else R="$R_PREV"; fi
  [ -z "$R" ] && continue
  args+=(-l "traefik.http.routers.$C-$k-http.rule=$R" -l "traefik.http.routers.$C-$k-http.entrypoints=http"
         -l "traefik.http.routers.$C-$k-http.middlewares=$C-https"
         -l "traefik.http.routers.$C-$k-http.service=$C"
         -l "traefik.http.routers.$C-$k-https.rule=$R" -l "traefik.http.routers.$C-$k-https.entrypoints=https"
         -l "traefik.http.routers.$C-$k-https.tls=true" -l "traefik.http.routers.$C-$k-https.tls.certresolver=letsencrypt"
         -l "traefik.http.routers.$C-$k-https.service=$C")
done
args+=(-l "traefik.http.routers.$C-main-https.middlewares=$C-www")
docker run "${args[@]}" nginx:1.27-alpine >/dev/null
sleep 3
docker ps --filter "name=$C" --format '  {{.Names}}: {{.Status}}'
code=$(docker exec "$C" wget -qO- -S http://127.0.0.1/ 2>&1 | grep -m1 -oE 'HTTP/[0-9.]+ [0-9]+' || true)
echo "✔ $NAME yayında (içeriden: ${code:-?}). Önizleme: https://$PREVIEW  Alan adları: $DOMAINS"
