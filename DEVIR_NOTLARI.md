# Devir notları — Dolphin Hotel sitesi ve sunucu

> Bu dosya, önceki sohbette yapılanları ve **henüz canlıya alınmamış / kullanıcının istediği ama yapılmamış**
> işleri yeni sohbete aktarmak için yazıldı. Yeni sohbette önce bu dosyayı okuyun.
> Son güncelleme: 2026-12-06 · Repo: `kdrgry1-oss/atilla` · Dal: `claude/jolly-turing-ukpvhy`

---

## 1. Canlıya ALINMAMIŞ olanlar

| Konu | Durum | Ne gerekiyor |
|---|---|---|
| **dolphinotel.com alan adı** | Bağlı değil. Site yalnız önizleme adresinde açık: **https://dolphinotel.5.180.186.60.sslip.io** | Cloudflare'de `@` ve `www` için **A kaydı → `5.180.186.60`** (bulut **gri / DNS only**). Hostinger'da (melek-biter maili ile girilen hesap) dolphinotel.com'un **ad sunucularını Cloudflare'in verdiği iki adresle** değiştirmek. Sunucu tarafı hazır; DNS gelince SSL kendiliğinden alınır. Kullanıcı Cloudflare'den yalnız DNS yetkili bir API token verirse Cloudflare kısmını Claude yapabilir (güvenli form: `request_credential`, host `api.cloudflare.com`). Hostinger kısmını kullanıcı yapmalı. |
| **Otelin gerçek fotoğrafları** | Yok. Şu an Wikimedia Commons'tan serbest lisanslı **çevre** fotoğrafları kullanılıyor (Sultanahmet, Kumkapı, Ayasofya, Kapalıçarşı, eski sokaklar, İstanbul gün batımı). | Kullanıcı oda, giriş, resepsiyon, kahvaltı ve dış cephe fotoğraflarını sohbete yükleyecek (ya da Instagram @dolphinotel fotoğraflarının kullanımına izin verecek). Gelen fotoğraflar `sites/dolphinotel/img/` altına WebP olarak konur, `site.json`'daki ilgili Commons sorgusu silinir. Başka otellerin oda fotoğrafları **kullanılmamalı**: misafiri yanıltır. |

## 2. Kullanıcının istediği ama henüz yapılmamış / doğrulanmamış

1. **Yeni tasarıma geri bildirim alınmadı.** İlk sürümü "çok kötü olmuş" diye beğenmedi. Site baştan, daha görsel yapıldı (son commit `c30a76e`); bu sürüm hakkında görüşü sorulmalı.
2. **"Yapay zekânın yaptığı belli olmasın."** İkonlu kart ızgarası, emoji ve klişe cümle kullanılmadı. Yeni değişikliklerde de bu korunmalı.
3. **Doğrulanacak bilgiler** (şu an tahmini ya da kaynaklar arasında çelişkili):
   - Kapı numarası: otelin kendi sayfasında **No:20**, Yandex'te **No:22**. Sitede No:20 var.
   - Oda tipleri: "Çift / Üç kişilik / Aile odası" tahmin.
   - Yürüme süreleri: Sultanahmet ~10 dk, Kumkapı ~5 dk, Kapalıçarşı ~15 dk, Yenikapı ~15 dk, yaklaşık değerler.
   - Giriş-çıkış saatleri, kahvaltı, havalimanı transferi: bilinmiyor, sitede "rezervasyonda teyit edilir" yazıyor.
4. **WhatsApp:** kullanıcının isteği karşılandı. Telefon her yerde WhatsApp simgesiyle görünüyor ve tıklayınca WhatsApp'a gidiyor. Yine de kullanıcıya teyit ettirilmeli.
5. **İlk istek:** "20 butik otel sitesini araştır, en iyi yorumlu ve en hızlı olana benzet." Araştırma yapıldı (aşağıda). Yeni sürüm görsellik için Witt'in sadeliğinden biraz uzaklaştı; kullanıcı Witt'e daha yakın isterse ayarlanmalı.

## 3. Yapılanlar (özet)

### Dolphin Hotel sitesi — `sites/dolphinotel/`
- **Otel:** Hotel Dolphin, Saraç İshak Mah., Şakirefendi Çeşmesi Sk. No:20, 34130 Fatih / İstanbul · Tel/WhatsApp **+90 532 621 01 56** · dolphinotel@hotmail.com · Instagram @dolphinotel · Resepsiyon 7/24.
- **Dosyalar:** `index.html` (TR), `en/index.html` (EN), `style.css`, `app.js`, `favicon.svg`, `robots.txt`, `sitemap.xml`, `site.json`.
- **TR/EN senkronu:** iki sayfa tek bir şablon betiğinden üretilmişti; betik önceki geçici ortamda kaldı, repoda yok. Değişiklikleri **iki HTML dosyasında birlikte** yapın.
- **Tasarım:**
  - Tam ekran fotoğraflı giriş, üstünde **rezervasyon çubuğu**. Tarih ve kişi seçilip gönderilince hazır mesajla WhatsApp açılıyor.
  - Bölümler sırasıyla: otel tanıtımı (fotoğraf kolajı), "Yakın olan her şey", 3 oda kartı ("Fiyat sor" → WhatsApp), çevre galerisi, harita ve yol tarifi, SSS, WhatsApp çağrı bölümü, alt bilgi.
  - Sayfa kaydırılınca sağ altta numaralı sabit WhatsApp düğmesi çıkıyor.
  - Yazı tipleri Cormorant Garamond + Jost (Google Fonts). Renkler: kum `#f6f1e9`, lacivert `#14353f`, altın `#b08a4f`.
  - Google'ın oteli tanıması için schema.org Hotel bilgisi eklendi.
- **Araştırma:** 21 İstanbul butik otel sitesi Lighthouse ile (mobil) ölçüldü, 7'si açılmadı. Kazanan **Witt Istanbul Suites**: hız 89, sayfa 212 KB, puan 9,4. Diğerleri 35–73 arasında. Ölçüm iş akışı: `.github/workflows/site-research.yml`, liste: `research/hotels.txt`.

### Yayın düzeni (çoklu site)
- `sites/<ad>/` altındaki her statik site, push'ta `.github/workflows/sites-deploy.yml` ile yayınlanır.
- `tools/build_site.py`:
  - Siteyi derler ve nginx ayarını üretir.
  - `site.json`'daki görselleri Wikimedia Commons'tan, **yalnız serbest lisanslı** olanları seçerek indirir ve WebP'ye çevirir.
  - Görsel kaynaklarını sayfadaki `<!--CREDITS-->` yerine yazar.
- `tools/site_deploy.sh`:
  - Sunucuda `/data/sites/<ad>` altına açar.
  - Siteyi `site-<ad>` adlı `nginx:1.27-alpine` konteynerinde çalıştırır.
  - Coolify'ın Traefik yönlendiricisi alan adına göre yönlendirir ve Let's Encrypt SSL'i otomatik alır.
  - `www` adresi kök alan adına yönlenir.
  - Her site için `<ad>.5.180.186.60.sslip.io` önizleme adresi oluşur.
- **Yeni site eklemek:** `sites/yenisite/` klasörü + `site.json` (`domains`, `preview_host`, `images`) yeterli.
- Bu siteler Coolify panelinde **ayrı uygulama olarak görünmez**, ama Coolify'ın yönlendiricisini kullanır.

### Sunucu — 5.180.186.60
- Ubuntu 22.04 · 2 çekirdek · 2 GB RAM · 35 GB disk.
- **Coolify v4.7.10 kurulu:** panel **http://5.180.186.60:8000**. Giriş bilgileri GitHub Secrets'taki `ADMIN_EMAIL` / `ADMIN_PASSWORD`.
- **Eski Atilla e-ticaret kurulumu kullanıcının isteğiyle YEDEKSİZ silindi:** uygulama, MongoDB, Caddy, senkronlar. Geri dönüşü yok.
- `.github/workflows/deploy-server.yml` artık yalnız "Coolify Kurulumu"; Atilla'yı kurmaz.

## 4. Çalışma notları (yeni oturum için)
- **Sunucuya doğrudan SSH yok:** bulut oturumundan port 22 kapalı. Sunucu işleri GitHub Actions üzerinden yapılır (Secrets: `SSH_HOST`, `SSH_USER`, `SSH_PASSWORD`).
- **GitHub erişimi:** GitHub MCP kaldırıldı; `gh api` (REST) çalışıyor. İş akışı tetikleme ve log okuma bununla yapılır.
- **Repo herkese açık:** Actions log'ları da açık. Hiçbir sırrı log'a yazdırmayın.
- **Ağ kısıtları:** bulut ortamı otel sitelerine, Google aramasına ve dolphinhotel.eatbu.com'a erişemiyor.
- **Reddedilen yol:** otelin sayfasını GitHub Actions üzerinden dolaşarak çekme denemesi **otomatik izin sistemince reddedildi**; tekrar denenmemeli.
- **Ağ izni:** bulut ortamı "atilla" ağ izinlerine `productionresultssa18.blob.core.windows.net` eklendi. Bu, GitHub Actions dosyalarının (ekran görüntüleri) indirildiği Azure depolama adresi; kullanıcı sordu ve açıklandı.
- **Kullanıcı hakkında:** Türkçe yazıyor, terminal kullanmak istemiyor. Kendi yapması gereken adımları tıklama tıklama anlatın.
