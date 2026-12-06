#!/usr/bin/env python3
"""Dolphin Hotel çok dilli sayfa üreteci.

Metinler src/i18n/<dil>.json dosyalarında. Bu betik her dil için sayfayı, sitemap.xml'i,
robots.txt'yi ve llms.txt'yi üretir. Çalıştır:  python3 sites/dolphinotel/src/gen.py
Türkçe kök adreste (/), diğer diller /<dil>/ altında yayınlanır.
"""
import html
import json
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
BASE = "https://dolphinotel.com"
ORDER = ["tr", "en", "ru", "uk", "fr", "de", "ar", "fa", "he"]
PHONE = "905326210156"
PHONE_TXT = "+90 532 621 01 56"
EMAIL = "dolphinotel@hotmail.com"
ADDR = "Saraç İshak Mah., Şakirefendi Çeşmesi Sk. No:20, 34130 Fatih / İstanbul"
MAPQ = quote("Dolphin Hotel, Şakirefendi Çeşmesi Sk. No:20, Saraç İshak, Fatih, İstanbul")
FONTS = {
    "base": "family=Cormorant+Garamond:ital,wght@0,500;1,400&family=Jost:wght@400;500",
    "ar": "family=Noto+Naskh+Arabic:wght@400;500;600",
    "fa": "family=Vazirmatn:wght@400;500;600",
    "he": "family=Frank+Ruhl+Libre:wght@400;500&family=Heebo:wght@400;500",
}
WA_SVG = ('<svg viewBox="0 0 32 32" aria-hidden="true"><path fill="currentColor" d="M16.04 3C9.4 3 4 8.36 4 14.97c0 2.11.56 4.17 1.62 5.99L4 29l8.26-1.6a12.1 12.1 0 0 0 3.78.6C22.68 28 28 22.64 28 16.03 28 9.42 22.68 3 16.04 3Zm0 22.83c-1.24 0-2.45-.2-3.6-.6l-.26-.09-4.9.95.99-4.75-.17-.28a10.6 10.6 0 0 1-1.6-5.6c0-5.86 4.78-10.63 10.66-10.63 5.87 0 10.6 4.77 10.6 10.63 0 5.86-4.75 10.37-9.72 10.37Zm5.84-7.94c-.32-.16-1.89-.93-2.18-1.03-.29-.11-.5-.16-.72.16-.21.32-.82 1.03-1 1.24-.19.21-.37.24-.69.08-.32-.16-1.35-.5-2.57-1.58-.95-.85-1.59-1.89-1.78-2.21-.18-.32-.02-.49.14-.65.15-.14.32-.37.48-.56.16-.19.21-.32.32-.53.1-.21.05-.4-.03-.56-.08-.16-.72-1.72-.98-2.36-.26-.62-.52-.53-.72-.54h-.61c-.21 0-.56.08-.85.4-.29.32-1.11 1.09-1.11 2.65s1.14 3.07 1.3 3.28c.16.21 2.24 3.42 5.43 4.8.76.33 1.35.52 1.81.67.76.24 1.45.21 2 .13.61-.09 1.89-.77 2.15-1.51.27-.75.27-1.38.19-1.51-.08-.14-.29-.22-.61-.38Z"/></svg>')
IDS = ["hotel", "laleli", "groups", "rooms", "location", "faq"]


def e(s):
    return html.escape(str(s), quote=True)


def path(code):
    return "/" if code == "tr" else f"/{code}/"


def wa(text):
    return f"https://wa.me/{PHONE}?text={quote(text)}"


def load():
    return {c: json.loads((HERE / "i18n" / f"{c}.json").read_text(encoding="utf-8")) for c in ORDER}


def schema(L, code):
    url = BASE + path(code)
    hotel = {
        "@context": "https://schema.org", "@type": "Hotel", "@id": BASE + "/#hotel",
        "name": "Dolphin Hotel Istanbul", "alternateName": L["schema_names"],
        "description": L["desc"], "url": url, "inLanguage": code,
        "telephone": "+" + PHONE, "email": EMAIL, "priceRange": "$",
        "image": [BASE + "/img/hero.webp"],
        "address": {"@type": "PostalAddress", "streetAddress": "Saraç İshak Mah., Şakirefendi Çeşmesi Sk. No:20",
                    "postalCode": "34130", "addressLocality": "Fatih", "addressRegion": "İstanbul", "addressCountry": "TR"},
        "areaServed": ["Laleli", "Kumkapı", "Aksaray", "Beyazıt", "Sultanahmet", "Fatih"],
        "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": L["amenity_24h"], "value": True}],
        "checkinTime": None, "openingHours": "Mo-Su 00:00-23:59",
        "sameAs": ["https://www.instagram.com/dolphinotel/"],
        "contactPoint": {"@type": "ContactPoint", "telephone": "+" + PHONE, "contactType": "reservations",
                         "url": f"https://wa.me/{PHONE}"},
    }
    hotel = {k: v for k, v in hotel.items() if v is not None}
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": code,
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                          for q, a in L["faq"]["items"]]}
    site = {"@context": "https://schema.org", "@type": "WebSite", "url": BASE + "/", "name": "Dolphin Hotel Istanbul",
            "inLanguage": ORDER}
    return "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>'
                     for x in (hotel, faq, site))


def page(code, all_):
    L = all_[code]
    p = path(code)
    rtl = L["dir"] == "rtl"
    msg = L["wa_msg"]
    alts = "\n".join(f'<link rel="alternate" hreflang="{c}" href="{BASE}{path(c)}">' for c in ORDER)
    alts += f'\n<link rel="alternate" hreflang="x-default" href="{BASE}/en/">'
    fonts = FONTS["base"] + ("&" + FONTS[code] if code in FONTS else "")
    nav = "".join(f'<a href="#{i}">{e(t)}</a>' for i, t in zip(IDS, L["nav"]))
    cur = ' aria-current="page"'
    langs = "".join(
        f'<li><a href="{path(c)}" hreflang="{c}" lang="{c}"{cur if c == code else ""}>'
        f'<b>{all_[c]["short"]}</b>{e(all_[c]["name"])}</a></li>' for c in ORDER)
    pill = lambda cls="wa wa-pill", label=True: (
        f'<a class="{cls}" href="{e(wa(msg))}" aria-label="WhatsApp {PHONE_TXT}">{WA_SVG}'
        f'<span class="num" dir="ltr">{PHONE_TXT}</span></a>')
    b = L["book"]
    opts = "".join(f'<option{" selected" if i == 1 else ""}>{e(o)}</option>' for i, o in enumerate(b["opts"]))
    I = L["intro"]
    F = L["facts"]
    facts = "".join(f'<li><b dir="ltr">{e(n)}</b><strong>{e(t)}</strong><p>{e(x)}</p></li>' for n, t, x in F["items"])
    T = L["trade"]
    trade = "".join(f'<li><strong>{e(t)}</strong><p>{e(x)}</p></li>' for t, x in T["items"])
    G = L["groups"]
    groups = "".join(f'<div><strong>{e(t)}</strong><p>{e(x)}</p></div>' for t, x in G["items"])
    R = L["rooms"]
    rooms = "".join(
        f'<article class="room"><span class="no" dir="ltr">0{i + 1}</span><h3>{e(t)}</h3><p>{e(x)}</p>'
        f'<a href="{e(wa(msg + " " + t))}">{e(R["ask"])}</a></article>' for i, (t, x) in enumerate(R["list"]))
    N = L["near"]
    imgs = ["kumkapi", "ayasofya", "carsi", "sokak", "bogaz"]
    near = "".join(
        f'<figure><img src="/img/{im}.webp" alt="{e(c + " · " + s)}" loading="lazy" width="900" height="700">'
        f'<figcaption>{e(c)}<small>{e(s)}</small></figcaption></figure>' for im, (c, s) in zip(imgs, N["figs"]))
    O = L["loc"]
    dl = "".join(f'<li>{e(a)}<span>{e(t)}</span></li>' for a, t in O["dl"])
    Q = L["faq"]
    faq = "".join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in Q["items"])
    C = L["cta"]
    Ft = L["foot"]
    foot_langs = " · ".join(f'<a href="{path(c)}" hreflang="{c}" lang="{c}">{e(all_[c]["name"])}</a>' for c in ORDER)
    return f"""<!doctype html>
<html lang="{code}" dir="{L['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(L['title'])}</title>
<meta name="description" content="{e(L['desc'])}">
<link rel="canonical" href="{BASE}{p}">
{alts}
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#14353f">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Dolphin Hotel Istanbul">
<meta property="og:locale" content="{L['og_locale']}">
<meta property="og:url" content="{BASE}{p}">
<meta property="og:title" content="{e(L['title'])}">
<meta property="og:description" content="{e(L['desc'])}">
<meta property="og:image" content="{BASE}/img/hero.webp">
<meta name="twitter:card" content="summary_large_image">
<meta name="geo.region" content="TR-34">
<meta name="geo.placename" content="Fatih, İstanbul">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{fonts}&display=swap">
<link rel="preload" as="image" href="/img/hero.webp" fetchpriority="high">
<link rel="stylesheet" href="/style.css">
{schema(L, code)}
</head>
<body>
<header class="hdr" id="hdr">
  <div class="wrap">
    <a class="logo" href="{p}" dir="ltr"><b>DOLPHIN</b><small>HOTEL · İSTANBUL</small></a>
    <nav class="menu" aria-label="Menu">{nav}</nav>
    <div class="hdr-right">
      <details class="langs"><summary aria-label="{e(Ft['langs'])}">{L['short']}</summary><ul>{langs}</ul></details>
      {pill()}
    </div>
  </div>
</header>

<section class="hero" id="top">
  <img src="/img/hero.webp" alt="{e(L['hero']['alt'])}" width="2000" height="1124" fetchpriority="high">
  <div class="wrap">
    <div class="eyebrow">{e(L['hero']['eyebrow'])}</div>
    <h1>{e(L['hero']['h1'])}</h1>
    <p>{e(L['hero']['p'])}</p>
  </div>
  <form class="book" id="book" data-msg="{e(b['msg'])}">
    <label><span>{e(b['in'])}</span><input type="date" name="in" required></label>
    <label><span>{e(b['out'])}</span><input type="date" name="out" required></label>
    <label><span>{e(b['guests'])}</span><select name="g">{opts}</select></label>
    <button type="submit">{WA_SVG}{e(b['btn'])}</button>
  </form>
</section>

<section class="intro" id="hotel">
  <div class="wrap">
    <div>
      <div class="eyebrow">{e(I['eyebrow'])}</div>
      <h2>{e(I['h2'])}</h2>
      <p class="lead">{e(I['lead'])}</p>
      {''.join(f'<p>{e(x)}</p>' for x in I['p'])}
      <div class="sign">{e(I['sign'])}</div>
    </div>
    <div class="collage">
      <img class="a" src="/img/sokak.webp" alt="{e(I['alt'][0])}" loading="lazy" width="1100" height="827">
      <img class="b" src="/img/carsi.webp" alt="{e(I['alt'][1])}" loading="lazy" width="900" height="1125">
    </div>
  </div>
</section>

<section class="facts">
  <div class="wrap">
    <div class="eyebrow">{e(F['eyebrow'])}</div>
    <h2>{e(F['h2'])}</h2>
    <ol>{facts}</ol>
  </div>
</section>

<section class="trade" id="laleli">
  <div class="wrap">
    <div>
      <div class="eyebrow">{e(T['eyebrow'])}</div>
      <h2>{e(T['h2'])}</h2>
      <p>{e(T['p'])}</p>
    </div>
    <ul class="tlist">{trade}</ul>
  </div>
</section>

<section class="groups" id="groups">
  <div class="wrap">
    <div class="eyebrow">{e(G['eyebrow'])}</div>
    <h2>{e(G['h2'])}</h2>
    <p class="gp">{e(G['p'])}</p>
    <div class="gcols">{groups}</div>
    <a class="wa wa-pill" href="{e(wa(G['wa']))}">{WA_SVG}{e(G['btn'])}</a>
  </div>
</section>

<section class="rooms" id="rooms">
  <div class="wrap">
    <div class="head"><div><div class="eyebrow">{e(R['eyebrow'])}</div><h2>{e(R['h2'])}</h2></div><p>{e(R['p'])}</p></div>
    <div class="rgrid">{rooms}</div>
  </div>
</section>

<section class="near" id="around">
  <div class="wrap">
    <div class="eyebrow">{e(N['eyebrow'])}</div>
    <h2>{e(N['h2'])}</h2>
    <p class="np">{e(N['p'])}</p>
    <div class="ngrid">{near}</div>
  </div>
</section>

<section class="loc" id="location">
  <div class="wrap">
    <div>
      <div class="eyebrow">{e(O['eyebrow'])}</div>
      <h2>{e(O['h2'])}</h2>
      <p class="addr" dir="ltr">{e(ADDR)}</p>
      <p>{e(O['p'])}</p>
      <ul class="dl">{dl}</ul>
      <a class="btn" href="https://www.google.com/maps/dir/?api=1&amp;destination={MAPQ}">{e(O['btn'])}</a>
    </div>
    <div class="map"><iframe title="Dolphin Hotel" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q={MAPQ}&amp;output=embed&amp;hl={code}"></iframe></div>
  </div>
</section>

<section class="faq" id="faq">
  <div class="wrap">
    <div class="eyebrow">{e(Q['eyebrow'])}</div>
    <h2>{e(Q['h2'])}</h2>
    {faq}
  </div>
</section>

<section class="cta">
  <div class="wrap">
    <div class="eyebrow">{e(C['eyebrow'])}</div>
    <h2>{e(C['h2'])}</h2>
    <p>{e(C['p'])}</p>
    {pill()}
  </div>
</section>

<footer>
  <div class="wrap">
    <div>
      <a class="logo" href="{p}" dir="ltr"><b>DOLPHIN</b><small>HOTEL · İSTANBUL</small></a>
      <p class="faddr" dir="ltr">{e(ADDR)}</p>
    </div>
    <div>
      <h4>{e(Ft['contact'])}</h4>
      <ul>
        <li>{pill("wa")}</li>
        <li><a href="mailto:{EMAIL}" dir="ltr">{EMAIL}</a></li>
        <li><a href="https://www.instagram.com/dolphinotel/" rel="noopener" dir="ltr">Instagram · @dolphinotel</a></li>
      </ul>
    </div>
    <div>
      <h4>{e(Ft['langs'])}</h4>
      <p class="flangs">{foot_langs}</p>
    </div>
  </div>
  <div class="base"><div class="wrap"><span>© <span id="y">2026</span> Dolphin Hotel İstanbul</span><span>{e(Ft['photos'])}: <!--CREDITS--></span></div></div>
</footer>

{pill("float")}
<script src="/app.js" defer></script>
</body>
</html>
"""


def sitemap():
    alts = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{c}" href="{BASE}{path(c)}"/>' for c in ORDER)
    alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE}/en/"/>'
    urls = "".join(f"\n  <url>\n    <loc>{BASE}{path(c)}</loc>{alts}\n  </url>" for c in ORDER)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            f'xmlns:xhtml="http://www.w3.org/1999/xhtml">{urls}\n</urlset>\n')


def llms(all_):
    en = all_["en"]
    lines = [
        "# Dolphin Hotel Istanbul",
        "",
        "> " + en["desc"],
        "",
        "Budget hotel in the Saraç İshak quarter of Fatih, Istanbul, between Laleli, Kumkapı and Sultanahmet.",
        "Suited to traders who shop in the Laleli wholesale district, and to sports teams, delegations and groups.",
        "",
        "## Facts",
        f"- Address: {ADDR}, Türkiye",
        f"- Reservations: WhatsApp / phone {PHONE_TXT} (https://wa.me/{PHONE})",
        f"- E-mail: {EMAIL}",
        "- Reception: open 24 hours",
        "- Nearby (approx. walking): Laleli wholesale shops ~15 min, Grand Bazaar ~15 min, Sultanahmet ~10 min,",
        "  Kumkapı Marmaray station ~10 min, Yenikapı transfer hub (Marmaray, M1, M2) ~15 min",
        "- Groups and teams: send dates and number of people on WhatsApp for a group offer",
        "- Rates: on request (depend on dates and group size)",
        "",
        "## Pages",
    ]
    lines += [f"- [{all_[c]['name']}]({BASE}{path(c)}): {all_[c]['title']}" for c in ORDER]
    return "\n".join(lines) + "\n"


def main():
    all_ = load()
    for c in ORDER:
        out = SITE / ("index.html" if c == "tr" else f"{c}/index.html")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(c, all_), encoding="utf-8")
        print("yazıldı:", out.relative_to(SITE))
    (SITE / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    (SITE / "llms.txt").write_text(llms(all_), encoding="utf-8")
    (SITE / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\nSitemap: https://dolphinotel.com/sitemap.xml\n", encoding="utf-8")
    print("sitemap.xml, llms.txt, robots.txt yazıldı")


if __name__ == "__main__":
    main()
