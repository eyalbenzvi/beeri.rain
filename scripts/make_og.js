// Renders og.png (1200x630), the picture shown when the site link is shared.
// Usage: node scripts/make_og.js   (needs Playwright; run after scripts/build.py when the hero design changes)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const root = path.resolve(__dirname, '..');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(root, 'index.html'));
  await p.addStyleTag({ content: `
    .top,.totop,#stats,#now,main>section:not(#hero),footer{display:none!important}
    html,body{height:630px;overflow:hidden}
    #hero{height:630px;display:flex;flex-direction:column}
    .sky{height:330px!important;min-height:0!important;flex:none}
    #hero>:not(.sky){flex:1;display:flex;align-items:center}
    #hero .wrap{max-width:none;width:100%;padding:0 64px}
    #hero h1{font-size:150px!important;line-height:.95!important}
    #sub{font-size:40px!important;max-width:none!important;margin-top:14px!important}` });
  await p.evaluate(() => { document.querySelector('#sub').textContent = 'יומן הגשמים של קיבוץ בארי, עונה אחרי עונה'; });
  await p.waitForTimeout(1500);
  await p.screenshot({ path: path.join(root, 'og.png') });
  await b.close();
})();
