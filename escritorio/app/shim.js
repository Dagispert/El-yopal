/* Shim de window.claude para la versión de escritorio.
   Implementa use("db" | "assets" | "downloads") con la misma forma que el artefacto,
   apoyado en window.yopalNativo (preload.js, IPC seguro). Las URLs "/_blob/<id>" las
   sirve el protocolo yopal:// desde el proceso principal. */
(function () {
  'use strict';
  const N = window.yopalNativo;
  if (!N) return; // sin preload (p. ej. abierto en un navegador): la página se comporta como "sin capacidades"

  const err = (code, msg) => Object.assign(new Error(msg || code), { code });

  /* ---------- db ---------- */
  function instantanea(id, datos) {
    return { id, exists: datos !== undefined && datos !== null, data: () => (datos == null ? undefined : JSON.parse(JSON.stringify(datos))) };
  }
  function docRef(col, id) {
    const ref = {
      id, path: col + '/' + id,
      get: async () => instantanea(id, await N.db.leer(col, id)),
      set: async (datos, opc) => { await N.db.guardar(col, id, datos, !!(opc && opc.merge)); },
      update: async (datos) => { await N.db.guardar(col, id, datos, true); },
      delete: async () => { await N.db.borrar(col, id); },
      onSnapshot: (ok, ko) => suscribir(col, async () => instantanea(id, await N.db.leer(col, id)), ok, ko)
    };
    return ref;
  }
  function suscribir(col, leer, ok, ko) {
    let vivo = true;
    const emitir = async () => { try { const s = await leer(); if (vivo) ok(s); } catch (e) { if (vivo && ko) ko(e); } };
    const quitar = N.db.alCambiar((c) => { if (c === col) emitir(); });
    emitir();
    return () => { vivo = false; quitar(); };
  }
  function consulta(col, filtros, orden, tope) {
    const q = {
      where: (campo, op, valor) => consulta(col, filtros.concat([[campo, op, valor]]), orden, tope),
      orderBy: (campo, dir) => consulta(col, filtros, orden.concat([[campo, dir === 'desc' ? -1 : 1]]), tope),
      limit: (n) => consulta(col, filtros, orden, n),
      get: async () => lista(),
      onSnapshot: (ok, ko) => suscribir(col, lista, ok, ko)
    };
    const cumple = (v, op, x) => {
      switch (op) {
        case '==': return v === x; case '!=': return v !== x;
        case '<': return v < x; case '<=': return v <= x; case '>': return v > x; case '>=': return v >= x;
        case 'in': return Array.isArray(x) && x.includes(v);
        case 'array-contains': return Array.isArray(v) && v.includes(x);
        default: throw err('invalid-argument', 'Operador no admitido: ' + op);
      }
    };
    async function lista() {
      let filas = (await N.db.lista(col)).filter(([, d]) => filtros.every(([c, op, x]) => cumple(d[c], op, x)));
      if (orden.length) filas.sort((a, b) => { for (const [c, dir] of orden) { if (a[1][c] < b[1][c]) return -dir; if (a[1][c] > b[1][c]) return dir; } return 0; });
      if (tope != null) filas = filas.slice(0, tope);
      const docs = filas.map(([id, d]) => instantanea(id, d));
      return { docs, size: docs.length, empty: !docs.length, forEach: (f) => docs.forEach(f) };
    }
    return q;
  }
  const db = {
    collection: (col) => Object.assign(consulta(col, [], [], null), {
      id: col,
      doc: (id) => docRef(col, id),
      add: async (datos) => docRef(col, await N.db.anadir(col, datos))
    }),
    doc: (ruta) => { const [col, id] = String(ruta).split('/'); if (!col || !id) throw err('invalid-argument', 'Ruta no válida: ' + ruta); return docRef(col, id); }
  };

  /* ---------- assets ---------- */
  const assets = {
    upload: async (blob) => {
      const bytes = await blob.arrayBuffer();
      return N.assets.subir(bytes, blob.type || '', blob.name || '');
    },
    list: () => N.assets.lista(),
    delete: (id) => N.assets.borrar(id)
  };

  /* ---------- downloads ---------- */
  const downloads = {
    save: async ({ filename, data }) => {
      const blob = data instanceof Blob ? data : new Blob([data]);
      const r = await N.descargas.guardar(String(filename), await blob.arrayBuffer(), blob.type || '');
      if (!r || !r.ok) throw err(r && r.cancelado ? 'declined' : 'error', r && r.cancelado ? 'El usuario ha cancelado.' : (r && r.error) || 'No se ha podido guardar.');
      return { filename: r.nombre, path: r.ruta };
    }
  };

  const capacidades = { db, assets, downloads };
  window.claude = {
    use: async (nombre) => {
      if (!capacidades[nombre]) throw err('unavailable', 'Capacidad no disponible: ' + nombre);
      return capacidades[nombre];
    }
  };
})();
