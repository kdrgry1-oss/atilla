// Her otel sitesinin masaüstü + mobil ekran görüntüsünü alır (tasarım incelemesi için).
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const sites = fs.readFileSync('research/hotels.txt', 'utf8').split('\n').map(s => s.trim()).filter(Boolean);
  fs.mkdirSync('out/shots', { recursive: true });
  const browser = await chromium.launch();
  for (const d of sites) {
    for (const [tag, vp] of [['desktop', { width: 1440, height: 900 }], ['mobile', { width: 390, height: 844 }]]) {
      const page = await browser.newPage({ viewport: vp, userAgent: tag === 'mobile'
        ? 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Version/17.0 Mobile Safari/604.1' : undefined });
      try {
        await page.goto('https://' + d, { waitUntil: 'networkidle', timeout: 45000 });
        await page.waitForTimeout(1500);
        await page.screenshot({ path: `out/shots/${d}-${tag}.jpg`, quality: 55, type: 'jpeg', fullPage: tag === 'desktop' });
        console.log('shot ok', d, tag);
      } catch (e) { console.log('shot fail', d, tag, String(e).slice(0, 120)); }
      await page.close();
    }
  }
  await browser.close();
})();
