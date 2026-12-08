// Copia marca/estudio/estudio.html a escritorio/app/index.html y lo adapta para escritorio:
//  - fuentes y jsPDF locales (sin internet)
//  - inyecta CSP y el shim de window.claude (app/shim.js)
//  - copia fuentes, jsPDF y los assets de marca (con las mismas claves/ids que el artefacto)
// Uso: npm run sync
const fs = require('fs');
const path = require('path');

const raiz = path.join(__dirname, '..');
const marca = path.join(raiz, '..', 'marca');
const app = path.join(raiz, 'app');
const nm = path.join(raiz, 'node_modules');

// Clave de ASSETS del artefacto -> archivo del repo
const ARCHIVOS = {
  logo_crema: 'assets/Logos/logotipo-crema.svg',
  logo_granate: 'assets/Logos/logotipo-granate.svg',
  logo_tinta: 'assets/Logos/logotipo-tinta.svg',
  solete_feliz: 'assets/Mascota/solete-feliz.svg',
  solete_guino: 'assets/Mascota/solete-guino.svg',
  solete_sorpresa: 'assets/Mascota/solete-sorpresa.svg',
  solete_tinta: 'assets/Mascota/solete-tinta.svg',
  galleta_choco: 'assets/Productos/galleta-foto.webp',
  galleta_lotus: 'assets/Productos/galleta-lotus.webp',
  galleta_pistacho: 'assets/Productos/galleta-pistacho.webp',
  vaso: 'assets/Productos/vaso-foto.png',
  lata: 'assets/Productos/bebida-lata.webp',
  snack: 'assets/Productos/snack-bolsa.png',
  chocolatina: 'assets/Productos/chocolatina.png'
};

function falla(m) { console.error('sync: ' + m); process.exit(1); }
function copia(de, a) { fs.mkdirSync(path.dirname(a), { recursive: true }); fs.copyFileSync(de, a); }

let html = fs.readFileSync(path.join(marca, 'estudio', 'estudio.html'), 'utf8');

// 1. Fuentes de Google -> locales
const reFuentes = /[ \t]*<link[^>]*(fonts\.googleapis\.com|fonts\.gstatic\.com)[^>]*>\r?\n?/g;
if (!reFuentes.test(html)) falla('no encuentro los <link> de Google Fonts');
let primera = true;
html = html.replace(reFuentes, () => { if (!primera) return ''; primera = false; return '<link rel="stylesheet" href="fuentes/fuentes.css">\n'; });

// 2. jsPDF de cdnjs -> local
const reJs = /<script src="https:\/\/cdnjs\.cloudflare\.com\/ajax\/libs\/jspdf\/[^"]*"><\/script>/;
if (!reJs.test(html)) falla('no encuentro el <script> de jsPDF');
html = html.replace(reJs, '<script src="vendor/jspdf.umd.min.js"></script>');

// 3. CSP + shim justo tras <title>
const csp = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self'; connect-src 'self' data: blob:; object-src 'none'; base-uri 'none'; form-action 'none'";
const reTitle = /<title>[^<]*<\/title>\r?\n?/;
if (!reTitle.test(html)) falla('no encuentro <title>');
html = html.replace(reTitle, (t) => t + '<meta http-equiv="Content-Security-Policy" content="' + csp + '">\n<script src="shim.js"></script>\n');

// 4. Comprobación: ninguna URL externa cargable
const externas = (html.match(/(?:src|href)="https?:\/\/[^"]+"/g) || []);
if (externas.length) falla('quedan referencias externas: ' + externas.join(', '));

fs.mkdirSync(app, { recursive: true });
fs.writeFileSync(path.join(app, 'index.html'), html);

// 5. Fuentes locales (latin + latin-ext)
const fuentes = [['sansita', 'Sansita', [800, 900]], ['figtree', 'Figtree', [400, 500, 600, 700, 800]], ['caveat-brush', 'Caveat Brush', [400]]];
const rangos = {
  'latin': 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD',
  'latin-ext': 'U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF'
};
let css = '/* Generado por npm run sync. Fuentes locales (@fontsource). */\n';
for (const [pkg, familia, pesos] of fuentes) {
  for (const peso of pesos) {
    for (const sub of ['latin-ext', 'latin']) {
      const f = `${pkg}-${sub}-${peso}-normal.woff2`;
      const de = path.join(nm, '@fontsource', pkg, 'files', f);
      if (!fs.existsSync(de)) falla('falta ' + de + ' (¿npm install?)');
      copia(de, path.join(app, 'fuentes', f));
      css += `@font-face{font-family:'${familia}';font-style:normal;font-display:swap;font-weight:${peso};src:url(${f}) format('woff2');unicode-range:${rangos[sub]}}\n`;
    }
  }
}
fs.writeFileSync(path.join(app, 'fuentes', 'fuentes.css'), css);

// 6. jsPDF
copia(path.join(nm, 'jspdf', 'dist', 'jspdf.umd.min.js'), path.join(app, 'vendor', 'jspdf.umd.min.js'));

// 7. Assets de marca con los ids del artefacto
const m = /const ASSETS = (\{[^}]+\});/.exec(html);
if (!m) falla('no encuentro ASSETS');
const assets = eval('(' + m[1] + ')');
const ids = {};
fs.rmSync(path.join(app, 'marca'), { recursive: true, force: true });
for (const [clave, url] of Object.entries(assets)) {
  const rel = ARCHIVOS[clave];
  if (!rel) falla('clave de ASSETS sin archivo asignado: ' + clave + ' (añádela a ARCHIVOS en scripts/sync.js)');
  const id = url.replace('/_blob/', '');
  copia(path.join(marca, rel), path.join(app, 'marca', path.basename(rel)));
  ids[id] = path.basename(rel);
}
fs.writeFileSync(path.join(app, 'marca', 'ids.json'), JSON.stringify(ids, null, 2) + '\n');
console.log('sync: app/ actualizado (' + Object.keys(ids).length + ' assets de marca).');
