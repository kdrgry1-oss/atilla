"""Statik siteyi yayına hazırlar: dosyaları kopyalar, site.json'daki görselleri Wikimedia Commons'tan
(yalnız serbest lisanslı) indirip WebP'ye çevirir, kaynak/lisans bilgisini sayfalara yazar, nginx ayarı üretir.
Kullanım: python tools/build_site.py sites/<ad> out/<ad>"""
import html
import io
import re
import json
import shutil
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

UA = {"User-Agent": "SiteBuilder/1.0 (static site build; contact via GitHub repository)"}
FREE = ("cc by", "cc-by", "cc0", "public domain", "pd")


def get(url, raw=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    return data if raw else json.loads(data)


def commons_image(query):
    q = urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
        "gsrsearch": f"{query} filetype:bitmap", "gsrlimit": 25, "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 2200})
    pages = (get(f"https://commons.wikimedia.org/w/api.php?{q}").get("query") or {}).get("pages") or {}
    for p in sorted(pages.values(), key=lambda x: x.get("index", 99)):
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata") or {}
        lic = (meta.get("LicenseShortName") or {}).get("value", "")
        if ii.get("mime") != "image/jpeg" or ii.get("width", 0) < 1600 or ii.get("width", 0) <= ii.get("height", 0) * 1.2:
            continue
        if not any(f in lic.lower() for f in FREE):
            continue
        artist = (meta.get("Artist") or {}).get("value", "")
        artist = re.sub(r"<[^>]+>", "", artist).strip() or "Wikimedia Commons"
        return {"url": ii.get("thumburl") or ii["url"], "page": ii.get("descriptionurl"), "license": lic,
                "artist": artist[:80], "title": p.get("title", "")}
    return None


def to_webp(data, out, ratio=2.55, width=1600):
    im = Image.open(io.BytesIO(data)).convert("RGB")
    w, h = im.size
    if w / h > ratio:
        tw, th = int(h * ratio), h
    else:
        tw, th = w, int(w / ratio)
    left, top = (w - tw) // 2, (h - th) // 2
    im = im.crop((left, top, left + tw, top + th)).resize((width, int(width / ratio)), Image.LANCZOS)
    im.save(out, "WEBP", quality=72, method=6)


NGINX = """server {
  listen 80;
  root /usr/share/nginx/html;
  index index.html;
  gzip on; gzip_types text/css application/javascript image/svg+xml application/xml text/plain;
  add_header X-Content-Type-Options nosniff always;
  add_header Referrer-Policy strict-origin-when-cross-origin always;
  location /img/ { expires 30d; add_header Cache-Control "public, max-age=2592000, immutable"; }
  location ~* \\.(css|js|svg)$ { expires 1d; }
  location / { try_files $uri $uri/ =404; }
}
"""


def main(src, dst):
    src, dst = Path(src), Path(dst)
    cfg = json.loads((src / "site.json").read_text())
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst / "html", ignore=shutil.ignore_patterns("site.json", "src"))
    img_dir = dst / "html" / "img"
    img_dir.mkdir(exist_ok=True)
    credits = []
    for spec in cfg.get("images", []):
        target = img_dir / f"{spec['out']}.webp"
        if target.exists():
            continue
        info = commons_image(spec["query"])
        if not info:
            print(f"!! görsel bulunamadı: {spec['query']}")
            continue
        to_webp(get(info["url"], raw=True), target, ratio=float(spec.get("ratio", 2.55)),
                width=int(spec.get("width", 1600)))
        credits.append(info)
        print(f"görsel: {spec['out']} <- {info['title']} ({info['license']})")
    credit_html = ", ".join(
        f'<a href="{html.escape(c["page"] or "")}" rel="noopener">{html.escape(c["artist"])}</a> ({html.escape(c["license"])})'
        for c in credits) + (" · Wikimedia Commons" if credits else "")
    for page in (dst / "html").rglob("*.html"):
        page.write_text(page.read_text().replace("<!--CREDITS-->", credit_html or "Dolphin Hotel"))
    (dst / "nginx.conf").write_text(NGINX)
    (dst / "site.json").write_text(json.dumps(cfg))
    print("hazır:", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
