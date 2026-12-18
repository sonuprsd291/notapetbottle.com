// Read-only: loads live pages, screenshots them as-is (before) and with the new CSS injected (after).
const { chromium, devices } = require('playwright');
const fs = require('fs');
const css = fs.readFileSync('theme/mu-plugins/napb-theme/napb-theme.css', 'utf8').split('/* 1.0.5.1')[1].replace(/^[\s\S]*?\*\//, '');
const pages = [['guide', '/guide/'], ['post', '/alternatives-to-plastic-water-bottles/']];
const views = [['desktop', { viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 2 }], ['mobile', devices['iPhone 13']]];
(async () => {
  const b = await chromium.launch();
  fs.mkdirSync('out', { recursive: true });
  for (const [vn, opts] of views) for (const [pn, path] of pages) {
    const ctx = await b.newContext({ ...opts, userAgent: (opts.userAgent || 'Mozilla/5.0 Chrome/131') });
    const p = await ctx.newPage();
    await p.goto('https://www.notapetbottle.com' + path + '?nocache=' + Date.now(), { waitUntil: 'networkidle', timeout: 90000 });
    await p.addStyleTag({ content: '.joinchat,#napb-popup,.napb-popup{display:none!important}' });
    const grid = p.locator(pn === 'guide' ? '.elementor-1816 .elementor-posts-container' : '.elementor-1800 .elementor-posts-container').first();
    await grid.scrollIntoViewIfNeeded();
    for (const img of await grid.locator('img').all()) { await img.scrollIntoViewIfNeeded(); }
    await p.waitForTimeout(1500);
    const shot = async (tag) => {
      const bb = await grid.boundingBox();
      const h = Math.min(bb.height, vn === 'mobile' ? 1400 : 1200);
      await p.screenshot({ path: `out/${pn}-${vn}-${tag}.png`, fullPage: true, clip: { x: 0, y: Math.max(0, bb.y - 40), width: p.viewportSize().width, height: h + 40 } });
      const m = await grid.evaluate(g => { const a = g.querySelector('article'); const t = a.querySelector('.elementor-post__thumbnail'); const i = t && t.querySelector('img'); const h3 = a.querySelector('.elementor-post__title');
        return { box: t && Math.round(t.getBoundingClientRect().height), img: i && Math.round(i.getBoundingClientRect().height), gap: Math.round(h3.getBoundingClientRect().top - (i ? i.getBoundingClientRect().bottom : 0)) }; });
      fs.appendFileSync('out/metrics.txt', `${pn} ${vn} ${tag} ${JSON.stringify(m)}\n`);
    };
    await shot('before');
    await p.addStyleTag({ content: css });
    await p.waitForTimeout(500);
    await shot('after');
    await ctx.close();
  }
  await b.close();
})();
// live check 18 Dec
