# El Yopal

Identidad visual de El Yopal (kiosco Urban Express: café, galletas artesanas, snacks y revistas).

- `marca/README.md`: libro de marca (voz, color, tipografía, logotipo, mascota, redes y web).
- `marca/tokens.json`: colores, tipografías, espacios, radios y sombras.
- `marca/assets/`: logotipos, el Solete (mascota), iconos y fotos del kiosco, en SVG/JPG.
- `marca/components/`: plantillas HTML de posts, historias, carta, pizarra y piezas web.
- `marca/logo-original/`: el logotipo original (JPG) y su trazado vectorial.
- `marca/scripts/`: `trace_logo.py` vectoriza el logotipo original; `make_svgs.py` genera los logotipos en cada tinta, el Solete y los iconos.

Tipografías: Sansita, Figtree y Caveat Brush (todas gratuitas en Google Fonts).

## Plugin «orquestar» de Claude Code

Modo líder para tareas grandes: Claude planea, reparte y revisa; un agente con Haiku explora y otro con Sonnet escribe el código. Para instalarlo en cualquier ordenador:

```
/plugin marketplace add Dagispert/El-yopal
/plugin install orquestar@el-yopal
```

Luego, en cualquier proyecto: `/orquestar:orquestar <tarea>`.
