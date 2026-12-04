# Mini Proyecto de Tareas

Aplicación web desarrollada con Flask para gestionar una lista de tareas. Equipo 3

## Integrantes

- Jose Manuel Martinez Gallego
- James David Ortiz Muñoz
- Carlos Steven Giraldo Medina
- Helen Orejuela Mancilla

## Descripción

La aplicación permite gestionar tareas: crearlas, modificarlas, eliminarlas y filtrarlas por estado. Los registros se almacenan en una base de datos PostgreSQL. La interfaz es simple y funcional, no requiere de autenticación ni funcionalidades adicionales a lo requerido dentro del parcial.

Este proyecto evolucionó a partir de la primera entrega (CRUD básico con Docker, Docker Compose, PostgreSQL y pruebas automatizadas), agregando en el Segundo Parcial dos nuevas funcionalidades y un flujo de Integración y Entrega Continua completo (CI + CD con publicación de imagen en GHCR), y en el Proyecto Final un flujo de **DevSecOps** (detección de secretos y de vulnerabilidades) y de **observabilidad** (logs, métricas y un dashboard de monitoreo).

## Tecnologías utilizadas

- Python 3.11
- Flask
- psycopg2 (driver de PostgreSQL)
- HTML / CSS
- PostgreSQL 16
- Docker y Docker Compose
- pytest (pruebas automatizadas)
- GitHub Actions (CI/CD)
- GitHub Container Registry (GHCR)
- Gitleaks (detección de secretos)
- Trivy (análisis de vulnerabilidades)
- prometheus_client, Prometheus (métricas)
- Grafana (visualización de métricas)
- Git y GitHub

## Arquitectura

La aplicación (`web`), la base de datos (`db`), Prometheus y Grafana corren en contenedores separados, comunicados mediante una red de Docker. El contenedor `web` se construye a partir del `dockerfile` del proyecto y expone el puerto `8080`. El contenedor `db` usa la imagen oficial `postgres:16` y se inicializa con el script `db/init.sql`. Prometheus (`monitoring/prometheus/prometheus.yml`) recolecta periódicamente las métricas que expone la aplicación en `/metrics`, y Grafana las consulta y visualiza en un dashboard.

## Funcionalidades

### CRUD base

- Crear tareas (texto, fecha límite y estado).
- Listar todas las tareas.
- Modificar una tarea existente.
- Eliminar una tarea.

### Funcionalidad A — Filtro por estado

Cada tarea tiene un estado: `pendiente`, `en_progreso` o `completada` (por defecto `pendiente`). Desde la página principal se puede filtrar la lista por estado usando los enlaces "Filtrar por estado" o visitando directamente `/?estado=en_progreso`. También existe un endpoint JSON equivalente en `/api/tareas?estado=completada` que devuelve el total y el listado filtrado.

El filtrado se implementó como una función pura y aislada (`filtrar_tareas_por_estado` en `app.py`), sin dependencias de Flask ni de la base de datos, lo que permite probarla con pruebas unitarias simples y rápidas (ver `tests/test_filtro_estado.py`).

### Funcionalidad B — Validación de fecha límite

Cada tarea ahora exige una `fecha_limite`. Al crear o editar una tarea, el backend valida (función `validar_fecha_limite` en `app.py`) que la fecha tenga un formato válido (`AAAA-MM-DD`) y que sea igual o posterior a la fecha actual. Si la validación falla, la aplicación responde con el código HTTP `400` y el mensaje `"Fecha límite inválida. Debe ser hoy o una fecha futura."`.

## Seguridad (DevSecOps)

El pipeline incluye dos controles de seguridad automatizados, cada uno como un workflow independiente de GitHub Actions que corre en cada `push` y `pull_request` contra `main`.

### Gitleaks — `.github/workflows/security-gitleaks.yml`

Escanea el historial del repositorio en busca de secretos o credenciales (API keys, contraseñas, tokens) expuestos accidentalmente en el código. Si encuentra alguno, el job falla.

### Trivy — `.github/workflows/security-trivy.yml`

Construye la imagen Docker de la aplicación y la escanea con [Trivy](https://trivy.dev/) en busca de vulnerabilidades conocidas (CVEs) de severidad `HIGH` o `CRITICAL`, tanto en el sistema operativo base como en las librerías de Python, ignorando únicamente las que no tienen corrección disponible (`ignore-unfixed: true`).

El primer análisis encontró 3 vulnerabilidades reales con corrección disponible (en una librería del sistema operativo y en herramientas de empaquetado de Python), corregidas actualizando esos paquetes en el `dockerfile` (`apt-get upgrade` y `pip install --upgrade pip setuptools wheel`). Un cuarto hallazgo (`CVE-2025-47273`) corresponde a una copia interna de `setuptools` que trae `pip` empaquetada (`pip/_vendor/setuptools`), que no es una dependencia directa de la aplicación ni se expone en tiempo de ejecución; en vez de ignorarlo sin explicación, se documentó y aceptó formalmente en el archivo [`.trivyignore`](./.trivyignore), que Trivy lee automáticamente.

Con eso, el análisis actual termina en 0 vulnerabilidades en todos los paquetes escaneados.

## Estructura del proyecto

```
mini-proyecto-tareas/
├── app.py
├── db/
│ └── init.sql
├── monitoring/
│ └── prometheus/
│ └── prometheus.yml
├── requirements.txt
├── requirements-dev.txt
├── dockerfile
├── docker-compose.yml
├── .trivyignore
├── .github/
│ └── workflows/
│ ├── ci.yml (CI: "Pruebas")
│ ├── docker-publish.yml (CD: "Publicar imagen Docker en GHCR")
│ ├── security-gitleaks.yml (DevSecOps: "Security - Gitleaks")
│ └── security-trivy.yml (DevSecOps: "Security - Trivy")
├── templates/
│ ├── index.html
│ └── editar.html
├── tests/
│ ├── conftest.py
│ ├── test_crud.py
│ ├── test_integracion.py
│ └── test_filtro_estado.py
└── README.md
```

## Configuración

La conexión entre la aplicación y PostgreSQL se configura mediante variables de entorno:

- `DB_HOST`: host de PostgreSQL (por defecto `db`, el nombre del servicio en Docker Compose)
- `DB_NAME`: nombre de la base de datos (`tareas_db`)
- `DB_USER`: usuario de PostgreSQL (`tareas_user`)
- `DB_PASSWORD`: contraseña del usuario (`tareas_pass`)

Estas variables ya vienen definidas en `docker-compose.yml` para desarrollo local.

## Cómo ejecutar el proyecto

1. Clona el repositorio:

```
git clone https://github.com/Stevensgm/mini-proyecto-tareas.git
cd mini-proyecto-tareas
```

2. Levanta todo el stack con un solo comando. Esto construye la imagen de la aplicación y levanta en conjunto la app, la base de datos, Prometheus y Grafana:

```
docker compose up --build
```

3. Abre en el navegador:

- Aplicación: `http://localhost:8080`
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3000` (usuario `admin`, clave `admin`)

4. Para detener los servicios: `docker compose down` (agrega `-v` solo si quieres borrar también los datos persistidos).

No se requiere instalar Python, PostgreSQL ni ninguna otra dependencia de forma manual; Docker Compose se encarga de todo.

Adicionalmente, cada vez que se integran cambios a `main` y las pruebas pasan, el pipeline de CD publica de forma automática una imagen lista para usar en GitHub Container Registry (ver más abajo), que puede descargarse con `docker pull ghcr.io/stevensgm/mini-proyecto-tareas:latest` para usarla fuera de este flujo local.

## Pruebas automatizadas

Para instalar las dependencias de desarrollo y ejecutar las pruebas localmente:

```
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Todas las pruebas sustituyen la conexión a PostgreSQL por una base de datos falsa en memoria (`tests/conftest.py`), por lo que no es necesario levantar Docker para ejecutarlas.

La suite actual (23 pruebas) se organiza en tres categorías:

- **Pruebas unitarias** (`tests/test_filtro_estado.py`, 8 pruebas): prueban la función pura `filtrar_tareas_por_estado` de forma aislada, sin depender de Flask ni de la base de datos (filtrado por cada estado válido, estado vacío/ausente/inválido, sin coincidencias, lista vacía).
- **Pruebas de integración** (`tests/test_integracion.py`, 2 pruebas): simulan un flujo completo a través de la aplicación Flask (crear → listar → editar → eliminar una tarea) usando el cliente de pruebas de Flask y la base de datos falsa, y verifican que cada solicitud HTTP genera el log estructurado correspondiente.
- **Pruebas de regresión del CRUD** (`tests/test_crud.py`, 13 pruebas): cubren las rutas existentes (crear, listar, editar, eliminar) y la validación de fecha límite (fecha de hoy válida, fecha futura válida, fecha pasada inválida, fecha vacía inválida, formato incorrecto inválido), garantizando que las nuevas funcionalidades no rompan el comportamiento previo del CRUD.

## Observabilidad: logs de la aplicación

La aplicación registra su inicialización, las solicitudes HTTP (método, ruta,
código de respuesta y duración) y los reintentos o fallos de conexión a la base
de datos. Cada entrada incluye fecha y hora, nivel de severidad y descripción.
No se registran los datos enviados en los formularios.

Los logs se envían a la salida del contenedor y se pueden consultar en tiempo
real con:

```powershell
docker compose logs -f web
```

Para consultar los logs sin seguimiento en tiempo real:

```powershell
docker compose logs web
```

## Observabilidad: métricas y dashboard (Prometheus + Grafana)

La aplicación expone un endpoint `/metrics` (mediante `prometheus_client`) con dos métricas:

- `http_requests_total`: contador de solicitudes HTTP, con etiquetas de método, ruta y código de respuesta.
- `http_request_duration_seconds`: histograma de la duración de cada solicitud.

Prometheus (`monitoring/prometheus/prometheus.yml`) scrapea ese endpoint cada 5 segundos y lo guarda como serie de tiempo; esto se puede verificar en `http://localhost:9090` en la pestaña **Targets**, donde el job `flask-app` debe aparecer en estado `UP`.

Grafana se conecta a Prometheus como fuente de datos (`http://prometheus:9090` dentro de la red de Docker) y visualiza esas métricas en un dashboard en tiempo real, mostrando cuántas solicitudes recibe la aplicación y cuánto se demora en responder, lo que permite detectar comportamientos anómalos (tráfico inusual o tiempos de respuesta elevados) sin depender únicamente de los logs.

## Integración y Entrega Continua (CI/CD)

### CI — `.github/workflows/ci.yml` ("Pruebas")

Se ejecuta automáticamente:
- En cada `pull_request` (abierto o actualizado), contra cualquier rama destino.
- En cada `push` a `main` o `master`.

El workflow instala las dependencias de `requirements-dev.txt` y corre `pytest -q`. Un Pull Request no puede fusionarse de forma segura a `main` si esta comprobación falla.

### CD — `.github/workflows/docker-publish.yml` ("Publicar imagen Docker en GHCR")

Se ejecuta automáticamente cuando el workflow "Pruebas" termina en `main` o `master`, y solo continúa si ese workflow terminó exitosamente (`workflow_run` + `if: conclusion == 'success'`). Es decir: solo se publica una imagen nueva si las pruebas pasaron.

Pasos del workflow:
1. Descarga el código del commit exacto que pasó las pruebas.
2. Inicia sesión en GHCR usando el `GITHUB_TOKEN` del propio repositorio (no requiere credenciales adicionales).
3. Construye la imagen Docker a partir del `dockerfile`.
4. Publica la imagen en GHCR con dos etiquetas: `latest` y el hash del commit (`<sha>`).

### Imagen publicada

- Registro: GitHub Container Registry (GHCR)
- Nombre completo de la imagen: `ghcr.io/stevensgm/mini-proyecto-tareas`
- Etiquetas disponibles: `latest` (siempre la versión más reciente que pasó CI en main) y una etiqueta por cada commit (`ghcr.io/stevensgm/mini-proyecto-tareas:<sha>`), útil para desplegar una versión específica.

```
docker pull ghcr.io/stevensgm/mini-proyecto-tareas:latest
```

## Persistencia

Se comprobó la persistencia de la siguiente manera:

1. Se crearon tareas desde la interfaz web.
2. Se ejecutó `docker compose down` (sin `-v`) y luego `docker compose up` nuevamente.
3. Se verificó que las tareas creadas anteriormente seguían disponibles en `http://localhost:8080`, incluyendo su estado y fecha límite.

## Git y trabajo colaborativo

Cada integrante trabajó en su propia rama (`feature/...`), con commits descriptivos de su avance, y abrió un Pull Request hacia `main`, revisado antes de mergear.

Ramas y Pull Requests de la primera entrega:
- `feature-aplicacion`
- `feature/docker` — [PR #11](https://github.com/Stevensgm/mini-proyecto-tareas/pull/11), [PR #22](https://github.com/Stevensgm/mini-proyecto-tareas/pull/22), [PR #23](https://github.com/Stevensgm/mini-proyecto-tareas/pull/23), [PR #24](https://github.com/Stevensgm/mini-proyecto-tareas/pull/24)
- `feature/base-datos` — [PR #13](https://github.com/Stevensgm/mini-proyecto-tareas/pull/13)
- `feature/compose` — [PR #14](https://github.com/Stevensgm/mini-proyecto-tareas/pull/14)
- `feature/mejora-interfaz-tareas` — [PR #16](https://github.com/Stevensgm/mini-proyecto-tareas/pull/16)
- `fix/conexion-db` — [PR #17](https://github.com/Stevensgm/mini-proyecto-tareas/pull/17)
- README y CI — [PR #18](https://github.com/Stevensgm/mini-proyecto-tareas/pull/18), [PR #20](https://github.com/Stevensgm/mini-proyecto-tareas/pull/20)

Ramas y Pull Requests del Segundo Parcial:
- `feature/filtro-estado` — [PR #25](https://github.com/Stevensgm/mini-proyecto-tareas/pull/25): endpoint y lógica de filtro por estado, pruebas unitarias nuevas (`tests/test_filtro_estado.py`) y actualización de `tests/conftest.py` para reconocer las nuevas consultas SQL sin romper las pruebas existentes.
- `feature/validacion-fecha-limite` — [PR #26](https://github.com/Stevensgm/mini-proyecto-tareas/pull/26): validación de fecha límite al crear/editar tareas, nuevas pruebas de regresión en `tests/test_crud.py`.

Ramas y Pull Requests del Proyecto Final (DevSecOps y Observabilidad):
- Gitleaks — [PR #28](https://github.com/Stevensgm/mini-proyecto-tareas/pull/28): workflow de detección de secretos expuestos.
- `feature/trivy-security` — [PR #29](https://github.com/Stevensgm/mini-proyecto-tareas/pull/29): workflow de análisis de vulnerabilidades de la imagen Docker con Trivy, corrección de las vulnerabilidades encontradas en el `dockerfile` y documentación de un hallazgo residual aceptado en `.trivyignore`.
- Logs estructurados de la aplicación: registro de inicio, solicitudes HTTP (con duración y código de respuesta) y errores de conexión a la base de datos.
- `feature/monitoring-prometheus-grafana` — [PR #31](https://github.com/Stevensgm/mini-proyecto-tareas/pull/31): endpoint `/metrics`, configuración de Prometheus y Grafana en `docker-compose.yml`.

Todas las ramas se integraron a `main` y la suite completa (23 pruebas) pasa sin regresiones sobre el estado combinado.
