# Propuesta de arquitectura del backend de Brasaland Digital

- **Para:** Nicolás Park (CTO) y el equipo Brasaland Digital
- **De:** Francisco Muñoz Dorado
- **Fecha:** 14 de diciembre de 2026
- **Estado:** propuesta para revisión antes del próximo sprint. Nada de lo que aquí se describe está implementado todavía.

Leyenda: ✅ comprobado en un archivo del repositorio o en una fuente oficial citada · ❓ propuesta o dato sin confirmar.

---

## 1. Resumen ejecutivo

Proponemos **una única API central en FastAPI, organizada como un monolito modular por dominios y con arquitectura en capas dentro de cada dominio** (router → servicio → repositorio). Los frontends (`uis/website`, `uis/backoffice`) son sistemas separados que hablan con la API solo por HTTP y JSON.

Las cuatro decisiones que más pesan:

1. **Un solo servicio, no microservicios.** Brasaland Digital es un equipo pequeño que parte casi de cero. Un solo despliegue es más fácil de operar y de entender. Es además lo que ya dice la plantilla del monorepo.
2. **Separar por dominio de negocio, no por tipo de archivo.** Cada dominio (locales, proveedores, inventario, ventas, pedidos) es una carpeta con su router, su servicio y su repositorio.
3. **Las reglas de negocio viven en la capa de servicio**, en un único lugar. Los routers solo traducen HTTP y los repositorios solo acceden a datos.
4. **Frontend y backend se comunican solo por la API, con CORS restringido y configuración por variables de entorno.** Nunca con acceso directo a datos ni con secretos en el navegador.

---

## 2. Qué estamos construyendo (contexto que condiciona la arquitectura)

Datos de `CONTEXT.md` y `company-choice.md` ✅:

| Rasgo de Brasaland | Consecuencia para la arquitectura |
|---|---|
| Cadena de 14 locales propios en Colombia y Florida, unas 115 personas. | Hay muchos usuarios internos, pero la carga es moderada. No se justifica una infraestructura distribuida. |
| Equipo digital pequeño en Medellín, que debe construir la plataforma casi desde cero. | Hay que priorizar lo simple de operar, de aprender y de probar. |
| **Dos países, dos monedas (COP y USD) y dos idiomas.** | Importes con moneda y horas con zona horaria deben ser conceptos de primera clase en la API. |
| Un punto de venta distinto en cada país, sin integración, y hojas de cálculo como sistemas de gestión. | La API será el punto de integración. Necesita una capa clara para entrar datos de varias fuentes. |
| Seis áreas con necesidades distintas: operaciones, compras, marketing, personas, formación y dirección. | Hay que separar por dominios para que las áreas puedan crecer sin pisarse. |
| El mandato del CTO: una **API central** (locales, menús, ventas, clientes, proveedores), telemetría en tiempo real y un pipeline de datos. | Una API central, con módulos claros, y la telemetría y los datos en carpetas propias (`data/`). |
| Reto elegido: **sistema inteligente de pedidos de ingredientes** (lunes antes de las 10:00 hora local, recargo del 8 % en emergencias, aprobación de Lucía Fernández por encima de 500 USD). | Es la primera pieza de producto. Tiene reglas de negocio claras que deben vivir en un único sitio. Un agente (n8n) consumirá la API. |

Decisiones que **ya vienen tomadas** por la plantilla del monorepo ✅ (`README.md`, `services/README.md`, `AGENTS.md` y `memory-bank/techContext.md` de la rama `feature/public-website`):

- Una única API central en FastAPI en `services/`, con routers o módulos por dominio, y sin microservicios al principio.
- Los frontends viven en `uis/` (web pública en `uis/website`, aplicación interna en `uis/backoffice`).
- Si dos carpetas necesitan los mismos tipos, se extraen a `packages/`.

---

## 3. Patrón arquitectónico elegido y por qué

### 3.1 La propuesta

**Arquitectura en capas, organizada por dominios, dentro de un monolito modular.**

```
Cliente HTTP (uis/*, agente n8n)
        │  JSON sobre HTTP
        ▼
┌─────────────────────────────────────────┐
│  Router (FastAPI)      ← capa de entrada │  valida y traduce HTTP
│  Servicio              ← capa de negocio │  reglas de Brasaland
│  Repositorio           ← capa de datos   │  único que toca el almacenamiento
└─────────────────────────────────────────┘
        ▼
   Almacenamiento (por decidir, ver 8)
```

Reglas de dependencia (solo se mira hacia abajo):

- El **router** llama al **servicio**. No toca el repositorio ni contiene reglas.
- El **servicio** llama al **repositorio** y a los servicios de otros dominios. No sabe nada de HTTP.
- El **repositorio** es lo único que sabe cómo se guardan los datos.
- Un dominio nunca importa el repositorio de otro dominio: usa su servicio.

### 3.2 Por qué encaja con Brasaland

1. **Equipo pequeño y arranque desde cero.** Un monolito modular se despliega, depura y entiende como una sola pieza. Los microservicios añadirían redes, despliegues y observabilidad por servicio que el equipo todavía no puede sostener. Además la plantilla del monorepo ya recomienda no dividir al principio.
2. **Reglas de negocio con valores concretos que no deben duplicarse.** El procedimiento de pedidos tiene valores precisos: 3 días mínimos de proteínas, recargo del 8 %, umbral de 500 USD, lunes antes de las 10:00. Las capas dejan un sitio claro para ellos (el servicio de pedidos) y `AGENTS.md` ya exige que vivan en un único lugar.
3. **Dos países y dos monedas.** Una capa de servicio permite aplicar en un solo punto las conversiones, la moneda de cada local y la hora local, en vez de repetirlas en cada endpoint.
4. **Integración con orígenes distintos.** Hoy hay un POS por país sin integración. Con repositorios y servicios, cada fuente nueva (POS de Colombia, POS de Florida, hojas de cálculo) se añade como una entrada más sin tocar las reglas.
5. **Crecimiento por áreas.** Las áreas de Brasaland piden cosas muy distintas (dashboards de ventas, plataforma de proveedores, fidelización, RR. HH., formación). Con una carpeta por dominio, cada área crece en su carpeta y el equipo puede repartirse el trabajo con pocos conflictos.
6. **Camino de salida.** Si una pieza necesita ejecutarse aparte (por ejemplo un proceso en segundo plano para la telemetría), un dominio bien aislado se puede extraer a un servicio propio. La plantilla permite un servicio aparte cuando haga falta de verdad, justificándolo en `techContext.md`.

### 3.3 Alternativas consideradas y por qué no

| Alternativa | Por qué no la elegimos ahora |
|---|---|
| **MVC clásico** | Pensado para aplicaciones que generan las vistas en el servidor. Aquí las interfaces son frontends separados que consumen JSON, así que no hay «vista» en el backend. Las capas router/servicio/repositorio recogen la parte útil de MVC (separar entrada, lógica y datos) sin la vista. |
| **Serverless (funciones sueltas)** | Es cómodo para tareas puntuales, pero el sistema necesita reglas compartidas entre muchas operaciones, integración con varias fuentes y, más adelante, telemetría casi en tiempo real. Repartir eso en funciones aisladas dificulta compartir las reglas y razonar sobre el conjunto. ❓ No hemos medido costes ni latencias: es una valoración de encaje, no un benchmark. |
| **Microservicios por área** | Multiplican la operación (despliegues, comunicación entre servicios, fallos parciales) con un equipo pequeño. La plantilla del monorepo recomienda lo contrario. Se reevaluará si un dominio lo exige. |
| **Todo en un único archivo o carpeta plana de routers** | Funciona con tres endpoints y se rompe con seis áreas. Se describe en la sección de riesgos. |

---

## 4. Estructura de carpetas propuesta

La API vive en **`services/api/`**, dentro del mapa de carpetas del monorepo (`AGENTS.md`: «los endpoints nuevos van en la API existente, no en servicios nuevos»). No se crean carpetas `backend/` ni `api/` en la raíz.

```
services/
└── api/
    ├── README.md  ·  README.es.md        # cómo ejecutarla (cada subcarpeta lleva la pareja)
    ├── pyproject.toml                    # dependencias
    ├── .env.example                      # variables de entorno, sin valores reales
    ├── app/
    │   ├── __init__.py
    │   ├── main.py                       # crea la app, CORS y registra los routers (corto)
    │   ├── dependencies.py               # dependencias compartidas (por ejemplo, get_settings)
    │   ├── core/                         # lo transversal, sin lógica de negocio de un dominio
    │   │   ├── config.py                 # configuración desde variables de entorno
    │   │   ├── money.py                  # tipo Importe = cantidad + moneda (COP | USD)
    │   │   ├── timezones.py              # hora local de un local, zonas IANA
    │   │   └── errors.py                 # errores de negocio y su traducción a HTTP
    │   └── domains/                      # UNA carpeta por dominio de negocio
    │       ├── restaurants/              # locales (país, moneda, zona horaria)
    │       ├── suppliers/                # proveedores y su historial de precios
    │       ├── catalog/                  # ingredientes y categorías
    │       ├── inventory/                # existencias por local e ingrediente
    │       ├── sales/                    # ventas que llegan de los puntos de venta
    │       └── ordering/                 # pedidos a proveedores (primer caso de uso)
    │           ├── router.py             # endpoints /purchase-orders
    │           ├── schemas.py            # modelos Pydantic de entrada y salida
    │           ├── service.py            # casos de uso: crear, confirmar, aprobar
    │           ├── rules.py              # ÚNICO lugar con 8 %, 500 USD, 3 días, lunes 10:00
    │           └── repository.py         # lectura y escritura de datos
    └── tests/
        ├── domains/ordering/             # espejo de app/domains
        └── test_health.py
```

Todos los dominios tienen la misma forma interna que `ordering/`. Si un dominio es muy pequeño, puede empezar con menos archivos, pero no mezcla capas.

### 4.1 Criterio de separación

1. **Primero por dominio de negocio** (qué cosa gestiona), porque así es como la empresa está organizada (áreas y responsables).
2. **Dentro de cada dominio, por responsabilidad** (entrada HTTP, negocio, datos).
3. **Lo transversal va a `core/`** y solo contiene lo que no pertenece a un dominio concreto (dinero, zonas horarias, configuración, errores).

### 4.2 Por qué por dominio y no por tipo de archivo

La documentación oficial de FastAPI muestra `app/routers/` con un archivo por tema (`users.py`, `items.py`) y una carpeta `internal/`. Es un punto de partida adecuado para aplicaciones pequeñas. Nosotros lo **adaptamos**: en lugar de una carpeta global `routers/`, otra `services/` y otra `repositories/` (cada una con seis archivos de seis áreas distintas), agrupamos por dominio. Así, quien trabaja en pedidos abre una sola carpeta. El coste es que hay algo más de carpetas. Lo compensamos con que todos los dominios tienen la misma forma.

### 4.3 Dónde encaja el resto del monorepo

| Carpeta | Relación con la API |
|---|---|
| `uis/website`, `uis/backoffice` | Frontends separados. Consumen la API por HTTP. |
| `packages/shared` (`@repo/shared-types`) | Tipos compartidos en TypeScript para los frontends. Se mantienen alineados con los `schemas.py` de la API. |
| `agents/` y `workflows/` | El agente de pedidos y los flujos n8n usan la API como cualquier otro cliente. No acceden a los datos por su cuenta. |
| `data/` | Pipelines y datos. El pipeline puede escribir datos que luego exponga la API. |
| `docs/` | Esta propuesta y las siguientes decisiones. |

---

## 5. Organización de endpoints y routers

Cada dominio expone **un router** (`APIRouter`) con su `prefix` y sus `tags`. `main.py` solo los incluye. Todas las rutas cuelgan de `/api/v1`, para poder evolucionar la API sin romper a los clientes.

```
app/main.py
  app = FastAPI(title="Brasaland API")
  CORS configurado desde la configuración
  incluye, bajo /api/v1: restaurants, suppliers, catalog, inventory, sales, ordering
  GET /health  (fuera de /api/v1)
```

### 5.1 Rutas por dominio (primera iteración)

| Dominio / router | Prefijo | Operaciones principales |
|---|---|---|
| `restaurants` | `/restaurants` | `GET /` lista de locales · `GET /{restaurant_id}` detalle (país, moneda, zona horaria) · `POST /` y `PATCH /{restaurant_id}` solo backoffice |
| `suppliers` | `/suppliers` | `GET /` · `GET /{supplier_id}` · `POST /` · `GET /{supplier_id}/price-history` |
| `catalog` | `/ingredients` | `GET /?category=` · `GET /{ingredient_id}` · `POST /` |
| `inventory` | `/stock` | `GET /?restaurant_id=` existencias de un local · `PUT /{restaurant_id}/{ingredient_id}` registrar la medición |
| `sales` | `/sales` | `POST /` registrar una venta desde un punto de venta · `GET /?restaurant_id=&from=&to=` · `GET /summary` totales separados por moneda |
| `ordering` | `/purchase-orders` | `GET /` · `POST /` crea un **borrador** · `GET /{order_id}` · `POST /{order_id}/confirm` lo confirma la persona · `POST /{order_id}/approve` aprobación de Lucía Fernández · `POST /{order_id}/cancel` |

Criterios de agrupación:

- **Por recurso de negocio**, con nombres en plural y en inglés (el código y las rutas en inglés; los textos de interfaz, en español, como dice la regla de dominio).
- **Las acciones que cambian el estado de un pedido** son subrecursos (`/confirm`, `/approve`, `/cancel`), porque el flujo del pedido (borrador → pendiente de aprobación → confirmado → entregado o cancelado) tiene reglas en el servicio y no es una simple edición de campos.
- **Un router nunca contiene una regla.** `POST /{order_id}/approve` solo llama a `service.approve(...)`, que comprueba quién aprueba y el umbral.

### 5.2 Cómo encaja el reto de pedidos

El agente de reposición **propone y avisa; la persona confirma**. En la API esto es literal:

1. El agente (n8n) lee `/stock` y `/sales` y crea un pedido en estado `draft` con `POST /purchase-orders`.
2. El servicio aplica `rules.py`: ¿es pedido de emergencia?, ¿lleva el 8 % de recargo?, ¿supera 500 USD o su equivalente en COP?
3. Si supera el umbral, el pedido pasa a `pending-approval` y espera `POST /{order_id}/approve` de Lucía Fernández.
4. Si no, lo confirma la persona responsable del local con `POST /{order_id}/confirm`.

El conjunto de estados coincide con el modelo del dominio de la rama `feature/domain-models` (`src/types/models.ts`: `draft`, `pending-approval`, `confirmed`, `delivered`, `cancelled`) ✅, de modo que los tipos de la API y los del dominio hablan el mismo idioma.

### 5.3 Dominios que vendrán después (no se construyen ahora)

Clientes y fidelización (Brasa Points), RR. HH., formación y recetas, y telemetría en tiempo real. Cada uno será otra carpeta en `domains/` con la misma forma. Se decidirá más adelante si la telemetría necesita un proceso aparte.

---

## 6. Investigación: cómo se estructura normalmente un proyecto FastAPI

### 6.1 Aplicaciones de varios archivos (documentación oficial)

La documentación oficial «Bigger Applications – Multiple Files» ✅ [F1] recomienda esta estructura:

```
app/
├── __init__.py
├── main.py              # crea la FastAPI y reúne todo; se mantiene corto
├── dependencies.py      # dependencias compartidas
├── routers/
│   ├── __init__.py
│   ├── items.py         # un módulo por tema, cada uno con su router
│   └── users.py
└── internal/
    ├── __init__.py
    └── admin.py         # módulos compartidos con otros proyectos
```

Ideas que tomamos de ahí:

- **`app/` es un paquete de Python** (cada carpeta lleva `__init__.py`) y `main.py` lo une todo. Lo copiamos tal cual.
- **Cada tema tiene su `APIRouter`**, que funciona como una «mini FastAPI» y admite `prefix`, `tags`, `dependencies` y `responses` por defecto para todas sus rutas. Lo usamos para el prefijo y las etiquetas de cada dominio.
- **`app.include_router(...)`** es lo que conecta cada router con la aplicación. Se importan los **módulos** (`from .routers import items, users`) y no la variable `router`, para que los routers no se pisen el nombre.
- **El mismo router puede incluirse con prefijos distintos** (por ejemplo `/api/v1` y `/api/latest`). Nos sirve para versionar la API.

Cómo influye en nuestras decisiones: mantenemos `main.py` y `dependencies.py` y la idea de un router por tema, pero movemos los routers dentro de cada dominio (ver 4.2).

### 6.2 Configuración y variables de entorno (documentación oficial)

La guía «Settings and Environment Variables» ✅ [F2] recomienda:

- Declarar la configuración como una clase `Settings` que hereda de `BaseSettings` (paquete `pydantic-settings`). Lee las variables de entorno sin distinguir mayúsculas, y las convierte y valida con Pydantic.
- Poder cargar un archivo `.env`.
- Crear la configuración mediante una **función dependencia con `@lru_cache`** (`get_settings`), y **no** como una instancia global en `config.py`. Así se crea una sola vez y se puede sustituir en las pruebas con `app.dependency_overrides`.

Cómo influye: tendremos `core/config.py` con la clase `Settings` y `dependencies.py` con `get_settings`. Las pruebas podrán inyectar una configuración propia. Los valores reales irán en el entorno y `.env.example` solo documentará los nombres.

### 6.3 La plantilla oficial full-stack de FastAPI

El repositorio `fastapi/full-stack-fastapi-template` ✅ [F3] muestra un proyecto completo. De lo que pudimos verificar:

- Separa `backend/` (FastAPI) y `frontend/` (React) en el mismo repositorio, cada uno con su README.
- Tiene un `.env` en la raíz y `backend` lo carga con `env_file="../.env"`.
- Su configuración exige un `SECRET_KEY` sin valor por defecto, y **rechaza el valor de ejemplo `changethis` fuera de desarrollo** (en desarrollo solo avisa). La idea de fallar pronto si un secreto no es real nos parece útil y la incorporamos como recomendación.
- Su README indica que el frontend se construye dentro de la aplicación del backend y se sirve desde el mismo dominio que la API.

Por qué **no** copiamos ese último punto: Brasaland tendrá al menos dos frontends separados (`uis/website` y `uis/backoffice`), probablemente en dominios distintos, así que el navegador hará peticiones entre orígenes y necesitaremos CORS (sección 7).

❓ **Límite de esta investigación:** no pudimos abrir el listado interno de `backend/app` de la plantilla (la web lo bloquea para lectura automática), así que **no afirmamos nada** sobre sus subcarpetas y no nos apoyamos en ellas. Solo usamos lo anterior.

---

## 7. Frontend y backend como sistemas separados

### 7.1 Un repositorio o varios

**Decisión: monorepo (el actual), con carpetas separadas `uis/` y `services/`.** Razones:

- El equipo es pequeño y los cambios de la API y de las pantallas suelen ir juntos.
- Se comparten tipos mediante `packages/shared`.
- Es la estructura que ya trae la plantilla del curso.

Coste: hay que vigilar que cada lado se pueda construir y desplegar por separado, y que ninguno importe archivos del otro. La comunicación es **solo** por la API.

### 7.2 Comunicación por API

- Formato **JSON sobre HTTP**, bajo `/api/v1`.
- FastAPI genera por sí mismo la documentación OpenAPI de la API a partir de las rutas y los modelos. La usaremos como **contrato** entre la API y los frontends. ❓ (no la hemos generado todavía: la API no existe).
- Los modelos Pydantic de `schemas.py` son la fuente de la verdad de las formas de datos. Los tipos de `packages/shared` deben corresponderse con ellos.
- Importes siempre con moneda (`{"amount": 1200.5, "currency": "USD"}`) e instantes en ISO 8601 **con zona** (`2026-12-14T09:30:00-05:00`), como ya exige la regla de dominio del repositorio.

### 7.3 CORS

Cuando un frontend en el navegador llama a una API de **otro origen** (protocolo + dominio + puerto), el navegador comprueba antes con una petición `OPTIONS` que la API lo permite. `http://localhost:3000` y `http://localhost:8000` son orígenes distintos ✅ [F4].

Decisiones:

- Se configura `CORSMiddleware` en `main.py`, con la lista de orígenes **leída de la configuración** (`CORS_ORIGINS`), distinta en cada entorno.
- **Orígenes explícitos, no `*`**. La documentación oficial advierte de que con `*` no funcionan las credenciales (cookies, cabecera `Authorization`), y de que con `allow_credentials=True` ni los orígenes, ni los métodos, ni las cabeceras pueden ser `*` ✅ [F4].
- En desarrollo se permiten los puertos que el devcontainer ya reenvía (3000 para el frontend, 8000 para la API) ✅ (`.devcontainer/devcontainer.json`, según `techContext.md`).
- Los métodos y cabeceras se limitan a los que usan los frontends.

### 7.4 Variables de entorno

| Variable | Dónde | Para qué |
|---|---|---|
| `CORS_ORIGINS` | API | Orígenes de frontend permitidos, separados por comas |
| `DATABASE_URL` ❓ | API | Conexión a datos (depende de la decisión de almacenamiento) |
| `SECRET_KEY` y demás secretos | API, solo servidor | Nunca en el repositorio ni en el frontend |
| `NEXT_PUBLIC_API_URL` | Frontend Next.js | Dirección base de la API |

Dos advertencias de la documentación de Next.js ✅ [F5] que condicionan el diseño:

1. **Solo las variables con el prefijo `NEXT_PUBLIC_` llegan al navegador**, y quedan **incrustadas en el JavaScript en el momento de construir** (`next build`). Por tanto, **jamás** debe ir un secreto en una variable `NEXT_PUBLIC_*`. Es una dirección pública.
2. Como se fijan al construir, **hay que construir el frontend de cada entorno con su propia `NEXT_PUBLIC_API_URL`** (desarrollo, pruebas, producción).

Los archivos `.env` reales no se suben al repositorio: se versiona solo `.env.example` con los nombres.

---

## 8. Decisiones técnicas iniciales (y lo que queda por decidir)

| Tema | Decisión propuesta | Justificación |
|---|---|---|
| Framework | FastAPI, una sola API en `services/api/` | Ya decidido por la plantilla. Routers por dominio y validación con Pydantic. |
| Versionado | Prefijo `/api/v1` | Evolucionar sin romper frontends ni agentes. |
| Validación | Modelos Pydantic en `schemas.py` | Es lo que FastAPI usa para validar y para la documentación. |
| Configuración | `Settings` + `get_settings` con `lru_cache` | Es la forma recomendada en la documentación oficial [F2]. |
| Reglas de negocio | Un `rules.py` por dominio, sin números sueltos en otros archivos | Lo exigen `AGENTS.md` y la regla de dominio. Se comprueba con `git grep`. |
| Dinero | Tipo `Importe` en `core/money.py`; los totales se calculan **por moneda** y no se suman COP con USD | Evita errores silenciosos. La conversión necesita un tipo de cambio que el briefing no fija ❓. |
| Tiempo | Instantes con zona; la «hora local del local» se obtiene del local (`America/Bogota`, `America/New_York`) | Medellín no cambia de hora y Miami sí. |
| Errores | Errores de negocio propios en `core/errors.py`, traducidos a respuestas HTTP en un solo punto | Los routers no construyen mensajes de error a mano. |
| Pruebas | `tests/` con la misma estructura que `app/domains` | Cada regla de `rules.py` se prueba de forma aislada. |
| Almacenamiento | ❓ **Pendiente** (`techContext.md` lo lista como «pendiente de decidir») | Los repositorios aíslan esta decisión: cambiarla no obliga a tocar routers ni servicios. |
| Autenticación y roles | ❓ **Pendiente** | Se necesitará al menos distinguir a quien aprueba pedidos (Lucía Fernández). Se decidirá antes de abrir los endpoints de escritura. |

No proponemos aquí herramientas que el curso no ha cubierto. Lo pendiente se decide con el equipo cuando haga falta, tal y como pide `AGENTS.md`.

### 8.1 Orden de construcción sugerido

1. Esqueleto: `main.py`, `core/config.py`, `GET /health`, CORS, `.env.example`, README.
2. Dominios de apoyo mínimos: `restaurants`, `suppliers`, `catalog`.
3. `inventory` y `sales`.
4. `ordering` completo, con `rules.py` y pruebas de cada regla.
5. Conectar el agente de pedidos y el frontend de backoffice.

---

## 9. Riesgos y puntos de atención

### 9.1 Qué puede salir mal si no se sigue la estructura

| # | Riesgo | Qué pasaría | Cómo se evita |
|---|---|---|---|
| 1 | **Poner todas las rutas en `main.py`** (o en un solo archivo de routers) | Con seis áreas el archivo se vuelve inmanejable, cada cambio genera conflictos entre compañeros y es difícil saber qué endpoint pertenece a quién. | Un router por dominio, e incluirlos desde `main.py` ✅ [F1]. |
| 2 | **Reglas de negocio dentro de los routers o repetidas** | El recargo del 8 % o el umbral de 500 USD acabarían copiados en varios sitios. Un cambio de política (por ejemplo, 10 %) dejaría pedidos calculados con reglas distintas, y no se detectaría. | Reglas solo en `rules.py`, llamadas desde el servicio. Revisión con `git grep`. |
| 3 | **Un dominio que usa directamente el repositorio de otro** | Aparecen dependencias circulares y cambiar cómo se guarda un dato rompe dominios ajenos. | Entre dominios solo se llaman servicios. |
| 4 | **CORS abierto con `*` «para que funcione»** | Cualquier web podría llamar a la API desde el navegador de un empleado, y las credenciales no funcionarían de todos modos ✅ [F4]. | Lista explícita de orígenes por entorno, en la configuración. |
| 5 | **Un secreto en una variable `NEXT_PUBLIC_*` o en un `.env` subido al repositorio** | Quedaría incrustado en el JavaScript público o en el historial de git. | Los secretos solo existen en la API. Solo se versiona `.env.example` ✅ [F5]. |
| 6 | **Importes sin moneda, u horas sin zona** | Sumar COP con USD o interpretar «lunes 10:00» en la hora equivocada de Miami produce errores silenciosos. | `Importe` y `timezones.py` obligatorios. Los totales se separan por moneda. |
| 7 | **Dividir en microservicios demasiado pronto** | El equipo gastaría su tiempo en despliegues y comunicación entre servicios en lugar de producto. | Una sola API. Un servicio aparte solo si se justifica en `techContext.md`. |
| 8 | **Frontend y API desincronizados** | Un cambio en un `schema` rompe pantallas sin que nadie lo vea. | La documentación OpenAPI como contrato y `packages/shared` alineado con `schemas.py`. |

### 9.2 Puntos de confusión detectados en el repositorio

- **README raíz y `services/README.md`** se contradicen levemente: uno habla de una API FastAPI central y el otro de «una subcarpeta por servicio». Seguimos la recomendación del README raíz: una sola API (`services/api/`) hasta que se decida otra cosa. Aparece ya anotado en `memory-bank/progress.md` de la rama `feature/public-website` ✅.
- **`.agents/` frente a `agents/`**: la primera es configuración de las herramientas de desarrollo y la segunda es código de producto (agentes de Brasaland). Esta propuesta solo habla de `agents/` como cliente de la API.
- **Estado de las ramas**: `main` no contiene todavía `AGENTS.md`, el `memory-bank/` ni los modelos de dominio. Estos están en las ramas `feature/agent-memory-bank`, `feature/public-website` y `feature/domain-models`. Este documento los cita ✅ pero **conviene fusionarlos** para que las reglas citadas existan en `main`.
- **Lo no verificado ❓**: no se ha construido ni ejecutado nada de la API. El devcontainer tampoco se ha ejecutado. Los orígenes y puertos de CORS vienen de su configuración, no de una prueba real.

---

## 10. Fuentes

- **[F1]** FastAPI, «Bigger Applications – Multiple Files»: https://fastapi.tiangolo.com/tutorial/bigger-applications/
- **[F2]** FastAPI, «Settings and Environment Variables»: https://fastapi.tiangolo.com/advanced/settings/
- **[F3]** Repositorio `fastapi/full-stack-fastapi-template`: https://github.com/fastapi/full-stack-fastapi-template (y su archivo `backend/app/core/config.py`)
- **[F4]** FastAPI, «CORS (Cross-Origin Resource Sharing)»: https://fastapi.tiangolo.com/tutorial/cors/
- **[F5]** Next.js, «How to use environment variables»: https://nextjs.org/docs/app/guides/environment-variables
- Documentos del propio repositorio: `CONTEXT.md`, `company-choice.md`, `README.md` y `services/README.md` (en `main`); `AGENTS.md`, `.agents/rules/` y `memory-bank/` (rama `feature/public-website`); `src/types/models.ts` (rama `feature/domain-models`).

Las páginas web se consultaron entre el 13 y el 14 de diciembre de 2026.
