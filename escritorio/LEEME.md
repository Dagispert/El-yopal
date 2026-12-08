# Estudio El Yopal para Windows

Programa de escritorio del configurador de piezas. Funciona sin internet.

## Instalar
1. Copia `yopal-estudio-setup-1.0.0.exe` al ordenador.
2. Haz doble clic. No pide permisos de administrador.
3. Se crean accesos directos en el escritorio y en el menú Inicio.

También hay `yopal-estudio-portable-1.0.0.exe`: se ejecuta sin instalar.

## Aviso de SmartScreen
El programa no está firmado. Windows enseñará «Windows protegió su PC».
Pulsa **Más información** y luego **Ejecutar de todas formas**. Solo pasa la primera vez.

## Dónde se guardan los datos
En `%APPDATA%\Estudio El Yopal`. Ahí van los diseños, el catálogo, el calendario y las fotos subidas.
Desde el programa: **Archivo → Abrir carpeta de datos**.
Al desinstalar, los datos no se borran.

## Copias de seguridad
- **Archivo → Exportar copia de seguridad…** crea un `.zip` con datos y fotos.
- **Archivo → Importar copia de seguridad…** restaura ese `.zip` y sustituye lo actual.
  Antes guarda lo actual en la carpeta `copia-previa`.

Para pasar tu trabajo a otro ordenador: exporta en uno e importa en el otro.

## Regenerar el instalador
Necesitas Node.js 20 o superior.

```
cd escritorio
npm install
npm run sync
npm run dist
```

Los archivos salen en `escritorio/dist/`.

- `npm run sync` copia `marca/estudio/estudio.html` a `app/` y le añade el puente con el programa. Úsalo siempre que mejores el configurador.
- `npm run dist` ya ejecuta `sync` antes de construir.
- En Linux no hace falta Wine: `scripts/construir.js` lo evita.
- Si cambias el icono del Solete, ejecuta `npm run iconos` (en Linux, con `xvfb-run -a npm run iconos`).
- Si añades una foto de marca al configurador, apúntala en la tabla `ARCHIVOS` de `scripts/sync.js`.
