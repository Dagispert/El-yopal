// Puente seguro entre la página y el proceso principal (contextIsolation activo).
const { contextBridge, ipcRenderer } = require('electron');

const escuchas = new Set();
ipcRenderer.on('db:cambio', (_e, col) => { escuchas.forEach((f) => { try { f(col); } catch (e) { /* nada */ } }); });

contextBridge.exposeInMainWorld('yopalNativo', {
  db: {
    lista: (col) => ipcRenderer.invoke('db:lista', col),
    leer: (col, id) => ipcRenderer.invoke('db:leer', col, id),
    guardar: (col, id, datos, fusionar) => ipcRenderer.invoke('db:guardar', col, id, datos, !!fusionar),
    anadir: (col, datos) => ipcRenderer.invoke('db:anadir', col, datos),
    borrar: (col, id) => ipcRenderer.invoke('db:borrar', col, id),
    alCambiar: (f) => { escuchas.add(f); return () => escuchas.delete(f); }
  },
  assets: {
    subir: (bytes, tipo, nombre) => ipcRenderer.invoke('assets:subir', bytes, tipo, nombre),
    lista: () => ipcRenderer.invoke('assets:lista'),
    borrar: (id) => ipcRenderer.invoke('assets:borrar', id)
  },
  descargas: {
    guardar: (nombre, bytes, tipo) => ipcRenderer.invoke('descargas:guardar', nombre, bytes, tipo)
  }
});
