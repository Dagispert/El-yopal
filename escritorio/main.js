// Estudio El Yopal · proceso principal de Electron
const { app, BrowserWindow, Menu, protocol, dialog, ipcMain, shell, session } = require('electron');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const AdmZip = require('adm-zip');

const ESQUEMA = 'yopal';
const DIR_APP = path.join(__dirname, 'app');
const ID_ASSET = /^[a-f0-9]{32}$/;
const NOMBRE_COL = /^[A-Za-z0-9_-]{1,40}$/;
const NOMBRE_DOC = /^[A-Za-z0-9_-]{1,64}$/;
const MAX_FOTO = 30 * 1024 * 1024;
const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2', '.ico': 'image/x-icon'
};

protocol.registerSchemesAsPrivileged([
  { scheme: ESQUEMA, privileges: { standard: true, secure: true, supportFetchAPI: true, corsEnabled: true, stream: true } }
]);

// Carpeta de datos fija: %APPDATA%\Estudio El Yopal (salvo que se indique --user-data-dir)
app.setName('Estudio El Yopal');
if (!app.commandLine.hasSwitch('user-data-dir')) app.setPath('userData', path.join(app.getPath('appData'), 'Estudio El Yopal'));

if (!app.requestSingleInstanceLock()) { app.quit(); }

let ventana = null;
const dirDatos = () => path.join(app.getPath('userData'), 'datos');
const dirFotos = () => path.join(app.getPath('userData'), 'fotos');
let marcaIds = {};
try { marcaIds = JSON.parse(fs.readFileSync(path.join(DIR_APP, 'marca', 'ids.json'), 'utf8')); } catch (e) { console.error('Sin ids de marca', e); }

/* ---------- Base de datos: un JSON por colección ---------- */
const colecciones = new Map(); // nombre -> Map(id -> datos)
function cargarCol(col) {
  if (!NOMBRE_COL.test(col)) throw new Error('Colección no válida');
  if (colecciones.has(col)) return colecciones.get(col);
  let m = new Map();
  try {
    const o = JSON.parse(fs.readFileSync(path.join(dirDatos(), col + '.json'), 'utf8'));
    if (o && typeof o === 'object') m = new Map(Object.entries(o));
  } catch (e) { if (e.code !== 'ENOENT') console.error('No se pudo leer la colección', col, e); }
  colecciones.set(col, m);
  return m;
}
function guardarCol(col) {
  const m = colecciones.get(col);
  fs.mkdirSync(dirDatos(), { recursive: true });
  const destino = path.join(dirDatos(), col + '.json');
  const tmp = destino + '.tmp';
  fs.writeFileSync(tmp, JSON.stringify(Object.fromEntries(m), null, 1));
  fs.renameSync(tmp, destino);
  for (const w of BrowserWindow.getAllWindows()) w.webContents.send('db:cambio', col);
}
function limpio(datos) {
  if (!datos || typeof datos !== 'object' || Array.isArray(datos)) throw new Error('Datos no válidos');
  const s = JSON.stringify(datos);
  if (s.length > 5e6) throw new Error('Documento demasiado grande');
  return JSON.parse(s);
}
const idDoc = (id) => { if (!NOMBRE_DOC.test(String(id))) throw new Error('Id no válido'); return String(id); };
const nuevoId = () => crypto.randomBytes(15).toString('base64url').replace(/[^A-Za-z0-9]/g, 'x').slice(0, 20);

ipcMain.handle('db:lista', (_e, col) => [...cargarCol(col).entries()]);
ipcMain.handle('db:leer', (_e, col, id) => cargarCol(col).get(idDoc(id)));
ipcMain.handle('db:guardar', (_e, col, id, datos, fusionar) => {
  const m = cargarCol(col); id = idDoc(id);
  const d = limpio(datos);
  m.set(id, fusionar && m.has(id) ? Object.assign({}, m.get(id), d) : d);
  guardarCol(col);
});
ipcMain.handle('db:anadir', (_e, col, datos) => {
  const m = cargarCol(col); const d = limpio(datos);
  let id; do { id = nuevoId(); } while (m.has(id));
  m.set(id, d); guardarCol(col);
  return id;
});
ipcMain.handle('db:borrar', (_e, col, id) => {
  const m = cargarCol(col);
  if (m.delete(idDoc(id))) guardarCol(col);
});

/* ---------- Fotos subidas ---------- */
function extensionDe(b) {
  if (b.length > 12 && b[0] === 0x89 && b[1] === 0x50 && b[2] === 0x4e && b[3] === 0x47) return '.png';
  if (b.length > 3 && b[0] === 0xff && b[1] === 0xd8 && b[2] === 0xff) return '.jpg';
  if (b.length > 12 && b.toString('latin1', 0, 4) === 'RIFF' && b.toString('latin1', 8, 12) === 'WEBP') return '.webp';
  return null;
}
function archivoFoto(id) {
  if (!ID_ASSET.test(id)) return null;
  try { const f = fs.readdirSync(dirFotos()).find((n) => n.startsWith(id + '.')); return f ? path.join(dirFotos(), f) : null; } catch (e) { return null; }
}
ipcMain.handle('assets:subir', (_e, bytes) => {
  const b = Buffer.from(bytes);
  if (!b.length || b.length > MAX_FOTO) throw new Error('Foto vacía o demasiado grande');
  const ext = extensionDe(b);
  if (!ext) throw new Error('Usa una imagen PNG, JPG o WebP.');
  const id = crypto.randomBytes(16).toString('hex');
  fs.mkdirSync(dirFotos(), { recursive: true });
  fs.writeFileSync(path.join(dirFotos(), id + ext), b);
  return { id, url: '/_blob/' + id };
});
ipcMain.handle('assets:lista', () => {
  try { return fs.readdirSync(dirFotos()).map((n) => n.replace(/\.[^.]+$/, '')).filter((id) => ID_ASSET.test(id)).map((id) => ({ id, url: '/_blob/' + id })); } catch (e) { return []; }
});
ipcMain.handle('assets:borrar', (_e, id) => {
  const f = archivoFoto(String(id));
  if (f) fs.unlinkSync(f);
});

/* ---------- Descargas con "Guardar como" ---------- */
let ultimaCarpeta = null;
function nombreSeguro(n) {
  n = path.basename(String(n)).replace(/[<>:"/\\|?*\u0000-\u001f]/g, '-').trim();
  return n || 'yopal';
}
ipcMain.handle('descargas:guardar', async (e, nombre, bytes) => {
  try {
    nombre = nombreSeguro(nombre);
    const ext = path.extname(nombre).slice(1).toLowerCase();
    const nombres = { png: 'Imagen PNG', svg: 'Imagen SVG', pdf: 'Documento PDF', jpg: 'Imagen JPG' };
    const win = BrowserWindow.fromWebContents(e.sender) || ventana;
    const r = await dialog.showSaveDialog(win, {
      title: 'Guardar como',
      defaultPath: path.join(ultimaCarpeta || app.getPath('downloads'), nombre),
      filters: ext ? [{ name: nombres[ext] || ext.toUpperCase(), extensions: [ext] }, { name: 'Todos los archivos', extensions: ['*'] }] : undefined
    });
    if (r.canceled || !r.filePath) return { ok: false, cancelado: true };
    fs.writeFileSync(r.filePath, Buffer.from(bytes));
    ultimaCarpeta = path.dirname(r.filePath);
    return { ok: true, nombre: path.basename(r.filePath), ruta: r.filePath };
  } catch (err) { return { ok: false, error: String(err && err.message || err) }; }
});

/* ---------- Copias de seguridad ---------- */
const MANIFIESTO = 'yopal-copia.json';
const ENTRADA_OK = /^(datos\/[A-Za-z0-9_-]{1,40}\.json|fotos\/[a-f0-9]{32}\.(png|jpg|webp))$/;
const hoy = () => new Date().toISOString().slice(0, 10);

async function exportarCopia() {
  const r = await dialog.showSaveDialog(ventana, {
    title: 'Exportar copia de seguridad',
    defaultPath: path.join(ultimaCarpeta || app.getPath('documents'), 'copia-yopal-' + hoy() + '.zip'),
    filters: [{ name: 'Copia de El Yopal (.zip)', extensions: ['zip'] }]
  });
  if (r.canceled || !r.filePath) return;
  try {
    const z = new AdmZip();
    z.addFile(MANIFIESTO, Buffer.from(JSON.stringify({ app: 'Estudio El Yopal', version: app.getVersion(), fecha: new Date().toISOString() }, null, 1)));
    if (fs.existsSync(dirDatos())) fs.readdirSync(dirDatos()).filter((n) => /\.json$/.test(n)).forEach((n) => z.addLocalFile(path.join(dirDatos(), n), 'datos'));
    if (fs.existsSync(dirFotos())) fs.readdirSync(dirFotos()).forEach((n) => z.addLocalFile(path.join(dirFotos(), n), 'fotos'));
    z.writeZip(r.filePath);
    ultimaCarpeta = path.dirname(r.filePath);
    dialog.showMessageBox(ventana, { type: 'info', message: 'Copia guardada.', detail: r.filePath });
  } catch (e) { dialog.showErrorBox('No se ha podido guardar la copia', String(e.message || e)); }
}

async function importarCopia() {
  const r = await dialog.showOpenDialog(ventana, {
    title: 'Importar copia de seguridad', properties: ['openFile'],
    filters: [{ name: 'Copia de El Yopal (.zip)', extensions: ['zip'] }]
  });
  if (r.canceled || !r.filePaths[0]) return;
  try {
    const z = new AdmZip(r.filePaths[0]);
    const entradas = z.getEntries().filter((x) => !x.isDirectory);
    if (!entradas.some((x) => x.entryName === MANIFIESTO)) throw new Error('Este archivo no es una copia de Estudio El Yopal.');
    const validas = entradas.filter((x) => ENTRADA_OK.test(x.entryName));
    if (validas.some((x) => x.header.size > MAX_FOTO + 1e7)) throw new Error('La copia contiene archivos demasiado grandes.');
    const c = await dialog.showMessageBox(ventana, {
      type: 'warning', buttons: ['Importar', 'Cancelar'], defaultId: 1, cancelId: 1,
      message: '¿Importar esta copia?',
      detail: 'Sustituye tus datos y fotos actuales. Guardamos los actuales en la carpeta "copia-previa" por si acaso.'
    });
    if (c.response !== 0) return;
    const base = app.getPath('userData'), previa = path.join(base, 'copia-previa');
    fs.rmSync(previa, { recursive: true, force: true });
    fs.mkdirSync(previa, { recursive: true });
    if (fs.existsSync(dirDatos())) fs.renameSync(dirDatos(), path.join(previa, 'datos'));
    if (fs.existsSync(dirFotos())) fs.renameSync(dirFotos(), path.join(previa, 'fotos'));
    fs.mkdirSync(dirDatos(), { recursive: true });
    fs.mkdirSync(dirFotos(), { recursive: true });
    for (const x of validas) fs.writeFileSync(path.join(base, x.entryName), x.getData());
    colecciones.clear();
    ventana.webContents.reload();
    dialog.showMessageBox(ventana, { type: 'info', message: 'Copia importada.' });
  } catch (e) { dialog.showErrorBox('No se ha podido importar la copia', String(e.message || e)); }
}

function crearMenu() {
  const plantilla = [
    { label: 'Archivo', submenu: [
      { label: 'Exportar copia de seguridad…', click: exportarCopia },
      { label: 'Importar copia de seguridad…', click: importarCopia },
      { type: 'separator' },
      { label: 'Abrir carpeta de datos', click: () => { fs.mkdirSync(app.getPath('userData'), { recursive: true }); shell.openPath(app.getPath('userData')); } },
      { type: 'separator' },
      { label: 'Salir', role: 'quit' }
    ] },
    { label: 'Edición', role: 'editMenu' },
    { label: 'Ver', submenu: [
      { role: 'resetZoom', label: 'Tamaño normal' }, { role: 'zoomIn', label: 'Acercar' }, { role: 'zoomOut', label: 'Alejar' },
      { type: 'separator' }, { role: 'togglefullscreen', label: 'Pantalla completa' }
    ] }
  ];
  Menu.setApplicationMenu(Menu.buildFromTemplate(plantilla));
}

/* ---------- Protocolo yopal://app/ ---------- */
function respuesta(buf, tipo, estado = 200) {
  return new Response(buf, { status: estado, headers: { 'Content-Type': tipo, 'Cache-Control': 'no-cache' } });
}
function servir(peticion) {
  const url = new URL(peticion.url);
  if (url.hostname !== 'app') return respuesta('No encontrado', 'text/plain', 404);
  let ruta;
  try { ruta = decodeURIComponent(url.pathname); } catch (e) { return respuesta('Petición no válida', 'text/plain', 400); }
  const blob = /^\/_blob\/([A-Za-z0-9]+)$/.exec(ruta);
  let archivo = null;
  if (blob) {
    const id = blob[1];
    if (marcaIds[id]) archivo = path.join(DIR_APP, 'marca', marcaIds[id]);
    else archivo = archivoFoto(id);
  } else {
    if (ruta === '/') ruta = '/index.html';
    const f = path.normalize(path.join(DIR_APP, ruta));
    if (f.startsWith(DIR_APP + path.sep) && !f.startsWith(path.join(DIR_APP, 'marca') + path.sep)) archivo = f;
  }
  if (!archivo) return respuesta('No encontrado', 'text/plain', 404);
  try { return respuesta(fs.readFileSync(archivo), MIME[path.extname(archivo).toLowerCase()] || 'application/octet-stream'); }
  catch (e) { return respuesta('No encontrado', 'text/plain', 404); }
}

function crearVentana() {
  ventana = new BrowserWindow({
    width: 1440, height: 900, minWidth: 1200, minHeight: 760,
    title: 'Estudio El Yopal', backgroundColor: '#FFFFFF', show: false,
    icon: path.join(__dirname, 'build', 'icon.png'),
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, nodeIntegration: false, sandbox: true, webSecurity: true }
  });
  ventana.once('ready-to-show', () => ventana.show());
  ventana.on('page-title-updated', (e) => e.preventDefault());
  ventana.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  ventana.webContents.on('will-navigate', (e, u) => { if (!u.startsWith(ESQUEMA + '://app/')) e.preventDefault(); });
  ventana.on('closed', () => { ventana = null; });
  ventana.loadURL(ESQUEMA + '://app/');
}

app.whenReady().then(() => {
  protocol.handle(ESQUEMA, servir);
  // Todo offline: se cancela cualquier petición que no sea local.
  session.defaultSession.webRequest.onBeforeRequest((d, cb) => {
    const ok = /^(yopal|data|blob|devtools|chrome-extension):/i.test(d.url);
    if (!ok) console.warn('Petición externa bloqueada: ' + d.url);
    cb({ cancel: !ok });
  });
  session.defaultSession.setPermissionRequestHandler((_wc, _p, cb) => cb(false));
  crearMenu();
  crearVentana();
  app.on('activate', () => { if (!BrowserWindow.getAllWindows().length) crearVentana(); });
});
app.on('second-instance', () => { if (ventana) { if (ventana.isMinimized()) ventana.restore(); ventana.focus(); } });
app.on('window-all-closed', () => app.quit());
