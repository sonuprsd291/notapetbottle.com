// node compare.js <orig.html> <converted.blocks.html> <cssdir> <outprefix> [width]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [orig, conv, cssdir, outp, W] = process.argv.slice(2);
const width = parseInt(W || '1440');
const origHtml = fs.readFileSync(orig, 'utf8');
let blocks = fs.readFileSync(conv, 'utf8').replace(/<!-- \/?wp:[^>]*-->\n?/g, '').replace(/class="wp-block-group /g, 'class="wp-block-group is-layout-flow wp-block-group-is-layout-flow ');
// replace shortcode text with the original rendered form markup
const formMatch = origHtml.match(/<div class=['"]gf_browser[\s\S]*?<\/form>\s*<\/div>/);
blocks = blocks.replace(/\[gravityform[^\]]*\]/g, formMatch ? formMatch[0] : '<div>FORM</div>');
// converted doc: original page with Elementor page div swapped, and every Elementor page-level CSS removed
let convHtml = origHtml.replace(/<div data-elementor-type="wp-(?:page|post)"[\s\S]*?(?=<footer|<div data-elementor-type="footer")/, blocks + '\n');
convHtml = convHtml.replace(/<link[^>]+(elementor|animation-addons|marquee)[^>]+>/g, m => /header-footer|hello-elementor/.test(m) ? m : '')
                   .replace(/<style id="elementor-frontend-inline-css"[\s\S]*?<\/style>/, '');
fs.writeFileSync(outp + '-conv.html', convHtml);
(async () => {
  const b = await chromium.launch();
  for (const [name, html] of [['orig', origHtml], ['conv', convHtml]]) {
    const p = await b.newPage({ viewport: { width, height: 900 } });
    await p.route('**/*', r => {
      const u = r.request().url();
      if (u.startsWith('https://www.notapetbottle.com/') && /\.css/.test(u)) {
        const f = path.join(cssdir, u.replace('https://www.notapetbottle.com/', '').replace(/\?.*/, '').replace(/\//g, '__'));
        if (fs.existsSync(f)) return r.fulfill({ body: fs.readFileSync(f), contentType: 'text/css' });
      }
      if (/\.(js)(\?|$)/.test(u)) return r.abort();
      if (u.startsWith('https://www.notapetbottle.com/') && /\.(webp|png|jpe?g|svg)/.test(u))
        return r.fulfill({ body: '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800"><rect width="100%" height="100%" fill="#c9c4bb"/></svg>', contentType: 'image/svg+xml' });
      if (u.startsWith('http') && !u.includes('fonts.g')) return r.abort();
      return r.continue();
    });
    await p.setContent(html, { waitUntil: 'load', timeout: 60000 }).catch(e => console.log('load', e.message));
    await p.addStyleTag({ content: ':root :where(.is-layout-flow) > *{margin-block-start:24px;margin-block-end:0}:root :where(.is-layout-flow) > :first-child{margin-block-start:0}.elementor-invisible{visibility:visible!important;opacity:1!important}.elementor-popup-modal,.joinchat{display:none!important}' });
    await p.waitForTimeout(800);
    const info = await p.evaluate(() => {
      const el = document.querySelector(".napb-el, [data-elementor-type=wp-page], [data-elementor-type=wp-post]");
      const r = el.getBoundingClientRect();
      const hs = [...el.querySelectorAll('h1,h2,h3,h4,p,a,img,input')].slice(0, 400).map(e => { const b = e.getBoundingClientRect(); return [e.tagName, Math.round(b.x), Math.round(b.y - r.y), Math.round(b.width), Math.round(b.height), (e.innerText || e.alt || '').trim().slice(0, 30), getComputedStyle(e).fontSize, getComputedStyle(e).fontFamily.split(',')[0]]; });
      return { h: Math.round(r.height), hs };
    });
    fs.writeFileSync(`${outp}-${name}.json`, JSON.stringify(info));
    const el = await p.$(".napb-el, [data-elementor-type=wp-page], [data-elementor-type=wp-post]");
    await el.screenshot({ path: `${outp}-${name}.png` });
    console.log(name, 'height', info.h, 'elements', info.hs.length);
    await p.close();
  }
  await b.close();
})();
