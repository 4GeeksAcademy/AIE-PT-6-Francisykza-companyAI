# Talent Pipeline Tracker · Brasaland

Herramienta interna del equipo de Personas y Cultura de Brasaland (115 personas, 14 restaurantes en Colombia y Florida) para seguir las candidaturas de selección: desde que llega la solicitud hasta que se presenta la oferta.

## Contexto de empresa reflejado

- Vocabulario en español y de hostelería: puestos sugeridos (jefe/a de cocina, cocinero/a de línea, mesero/a, cajero/a…), porque la rotación en cocina es alta y es donde más vacantes hay.
- Estados: Recibida, En proceso, Seleccionada, Descartada.
- Etapas: Pendiente, Revisión de CV, Entrevista personal, Entrevista técnica, Oferta presentada.
- Pensado para reducir el tiempo de cobertura de vacantes: filtros por estado/etapa, búsqueda y cambio de estado en un solo paso.

## Funcionalidades

- `/` listado con búsqueda (nombre/correo), filtros por estado y etapa y paginación. Los filtros viven en la URL (se pueden compartir y se conservan al volver desde una ficha).
- `/candidates/[id]` ficha completa, cambio de estado/etapa (PATCH), notas (añadir/eliminar).
- `/candidates/new` y `/candidates/[id]/edit` formularios con validación (POST / PUT).
- Estados de interfaz: cargando, éxito y error (con reintento).

## Estructura

```
app/          rutas (App Router)
components/   piezas de interfaz
hooks/        useFetch, useCandidateFilters
services/     llamadas a la API (records.ts)
lib/          cliente HTTP, etiquetas, formato, validación
types/        tipos TypeScript de la API
```

No se usan librerías de estado: cada pantalla es dueña de sus datos y se evita pasar props a varios niveles.

## Cómo ejecutarlo

```bash
cp .env.example .env.local   # URL de la API
npm install
npm run dev                  # http://localhost:3000
```

`.env.local` no se sube al repositorio. Tras cambiarlo hay que reiniciar `npm run dev`.

API: https://playground.4geeks.com/tracker/api/v1
