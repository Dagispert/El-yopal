// Renderiza cada HTML a ../nombre.png y avisa de solapes y márgenes. Uso: node render.js [filtro]
const path = require('path'), fs = require('fs');
let pw; try { pw = require('playwright'); } catch { pw = require('/opt/node-tools/node_modules/playwright'); }
(async () => {
  const b = await pw.chromium.launch();
  const p = await b.newPage();
  for (const f of fs.readdirSync(__dirname).filter(f => f.endsWith('.html') && f.includes(process.argv[2] || '')).sort()) {
    const n = f.slice(0, -5), h = n.endsWith('historia') ? 1920 : 1350;
    await p.setViewportSize({ width: 1080, height: h });
    await p.goto('file://' + path.join(__dirname, f));
    await p.evaluate(() => Promise.all([...document.fonts].filter(x => /latin|U\+0/.test(x.unicodeRange)).map(x => x.load())).then(() => document.fonts.ready));
    await p.waitForTimeout(150);
    const avisos = await p.evaluate(H => {
      const out = [], caja = e => {
        if (e.classList.contains('txt') && !e.classList.contains('precio') && getComputedStyle(e).borderTopWidth === '0px' && getComputedStyle(e).display === 'block') {
          const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect();
        }
        return e.getBoundingClientRect();
      };
      const els = [...document.querySelectorAll('.txt,.logo,.sol,.ph,.marco')].map(e => ({ e, r: caja(e), k: e.className, s: (e.textContent || e.dataset.n || '').slice(0, 22) || e.getAttribute('src')?.split('/').pop() }));
      const margen = H > 1350 ? 250 : 96;
      for (const a of els) if (/txt|logo|sol/.test(a.k) && !/aviso/.test(a.k) && (a.r.left < 90 || a.r.right > 990 || a.r.top < margen - 14 || a.r.bottom > H - (H > 1350 ? 250 : 70)))
        out.push(`margen ${a.s} [${[a.r.left, a.r.top, a.r.right, a.r.bottom].map(Math.round)}]`);
      for (let i = 0; i < els.length; i++) for (let j = i + 1; j < els.length; j++) {
        const a = els[i], c = els[j];
        if (a.k === 'ph' && c.k === 'ph') continue;
        const w = Math.min(a.r.right, c.r.right) - Math.max(a.r.left, c.r.left), h = Math.min(a.r.bottom, c.r.bottom) - Math.max(a.r.top, c.r.top);
        if (w > 4 && h > 4) out.push(`solape ${a.s} / ${c.s} ${Math.round(w)}x${Math.round(h)}`);
      }
      return out;
    }, h);
    await p.screenshot({ path: path.join(__dirname, '..', n + '.png') });
    console.log(n, avisos.length ? '\n   ' + avisos.join('\n   ') : 'ok');
  }
  await b.close();
})();
