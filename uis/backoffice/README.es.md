# `uis/backoffice` — Backoffice de Brasaland

Interfaz web interna. Sin herramientas de compilación: HTML, CSS y JavaScript que el navegador abre tal cual.

## Qué hay

- **Menú** a la izquierda: *Inicio* y *Análisis de incidencias*.
- **Análisis de incidencias**: arrastra o elige un CSV → la página lo envía a la API → muestra el resumen (totales, válidos/inválidos, por categoría, por estado, satisfacción), avisa de los registros inválidos con su tipo y su línea, y permite **descargar `results.csv`**.
- Estados de pantalla: analizando, error con botón **Reintentar**, y resultado.

## Ejecutar

1. Arranca la API (ver `services/api/README.es.md`), en http://localhost:8000.
2. En otra terminal:

```bash
cd uis/backoffice
python -m http.server 5173
```

3. Abre http://localhost:5173 y entra en **Análisis de incidencias**.

Si la API está en otra dirección, cámbiala en `js/config.js` y añade el origen de la página a `CORS_ORIGINS` en la API.

## Estructura

```
index.html          menú y contenedor
css/styles.css      estilos (modo claro/oscuro, móvil)
js/main.js          rutas del menú
js/api.js           llamadas a la API
js/pages/           una página por archivo (home, incidents)
```

El contenido del CSV se pinta siempre como texto (nunca como HTML), así que un archivo malicioso no puede inyectar código en la página.
