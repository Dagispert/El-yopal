// Genera build/icon.png (512) y build/icon.ico (256,128,64,48,32,16) desde el icono pequeño del Solete.
// Se ejecuta con Electron: npx electron scripts/iconos.js (en Linux, bajo xvfb-run).
const { app, BrowserWindow } = require('electron');
const fs = require('fs');
const path = require('path');
app.commandLine.appendSwitch('no-sandbox');
app.disableHardwareAcceleration();
const svg = fs.readFileSync(path.join(__dirname, '..', '..', 'marca', 'assets', 'Logos', 'icono-pequeno.svg'), 'utf8');
const out = path.join(__dirname, '..', 'build');
const tam = [256, 128, 64, 48, 32, 16];

let ventana;
async function raster(n) {
  if (!ventana) {
    ventana = new BrowserWindow({ width: 512, height: 512, show: false, useContentSize: true, transparent: true, frame: false, webPreferences: { offscreen: true } });
    await ventana.loadURL('data:text/html;charset=utf-8,<body style="margin:0;background:transparent"></body>');
  }
  const html = svg.replace(/width="512" height="512"/, `width="${n}" height="${n}"`);
  await ventana.webContents.executeJavaScript(`document.body.innerHTML = ${JSON.stringify(html)}; 0`);
  await new Promise((r) => setTimeout(r, 300));
  const img = await ventana.webContents.capturePage({ x: 0, y: 0, width: n, height: n });
  return img.resize({ width: n, height: n }).toPNG();
}
function ico(pngs) {
  const cab = Buffer.alloc(6 + 16 * pngs.length);
  cab.writeUInt16LE(1, 2); cab.writeUInt16LE(pngs.length, 4);
  let off = cab.length;
  pngs.forEach(([n, b], i) => {
    const p = 6 + 16 * i;
    cab[p] = n >= 256 ? 0 : n; cab[p + 1] = n >= 256 ? 0 : n;
    cab.writeUInt16LE(1, p + 4); cab.writeUInt16LE(32, p + 6);
    cab.writeUInt32LE(b.length, p + 8); cab.writeUInt32LE(off, p + 12);
    off += b.length;
  });
  return Buffer.concat([cab, ...pngs.map(([, b]) => b)]);
}
app.whenReady().then(async () => {
  fs.mkdirSync(out, { recursive: true });
  fs.writeFileSync(path.join(out, 'icon.png'), await raster(512));
  const pngs = [];
  for (const n of tam) pngs.push([n, await raster(n)]);
  fs.writeFileSync(path.join(out, 'icon.ico'), ico(pngs));
  console.log('Iconos generados en build/');
  app.quit();
});
