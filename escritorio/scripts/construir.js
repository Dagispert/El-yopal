// Construye el instalador de Windows con electron-builder.
// En Linux/macOS, electron-builder necesita Wine para generar el desinstalador de NSIS.
// Para no depender de Wine, aquí se usa la ruta que el propio electron-builder tiene para
// macOS Catalina: extraer el desinstalador del instalador leyendo el ejecutable (UninstallerReader).
const path = require('path');
const args = process.argv.slice(2);
if (process.platform !== 'win32') {
  const mv = require('app-builder-lib/out/util/macosVersion');
  mv.isMacOsCatalina = () => true;
}
const { build, Platform, Arch } = require('electron-builder');
const dir = args.includes('--dir');
build({ projectDir: path.join(__dirname, '..'), publish: 'never', targets: Platform.WINDOWS.createTarget(dir ? 'dir' : undefined, Arch.x64) })
  .then((r) => { if (r && r.length) console.log('\nGenerado:\n  ' + r.join('\n  ')); })
  .catch((e) => { console.error(e); process.exit(1); });
