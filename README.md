# Mini Proyecto de Tareas

Aplicación web desarrollada con Flask para gestionar una lista de tareas. Equipo 3

## Integrantes

- Jose Manuel Martinez Gallego
- James David Ortiz Muñoz
- Carlos Steven Giraldo Medina
- Helen Orejuela Mancilla

## Descripción

La aplicación permite gestionar tareas: crear, modificar y eliminar registros almacenados en una base de datos PostgreSQL. La interfaz es simple y funcional, no requiere de autenticación ni funcionalidades adicionales a lo requerido dentro del parcial.

## Tecnologías utilizadas

- Python
- Flask
- HTML
- PostgreSQL 16
- Docker
- Docker Compose
- Git y GitHub

## Arquitectura

La aplicación web (web) y la base de datos (db) corren en contenedores separados, comunicados mediante una red de Docker.

## Estructura del proyecto

mini-proyecto-tareas/
├── app.py
├── db/
│   └── init.sql
├── requirements.txt
├── dockerfile
├── docker-compose.yml
├── templates/
│   ├── index.html
│   └── editar.html
└── README.md

## Configuración

La conexión entre la aplicación y PostgreSQL se configura mediante variables de entorno definidas en el archivo docker-compose.yml:

- DB_HOST: Host de PostgreSQL
- DB_NAME: Nombre de la base de datos
- DB_USER: Usuario de PostgreSQL
- DB_PASSWORD: Contraseña del usuario de PostgreSQL

## Cómo ejecutar el proyecto

1. Clona el repositorio:

git clone https://github.com/Stevensgm/mini-proyecto-tareas.git
cd mini-proyecto-tareas

2. Levanta los servicios con Docker Compose:

docker compose up --build

3. Abre el navegador en:

http://localhost:8080

4. Usa la interfaz para crear, modificar y eliminar tareas.
5. Para detener los servicios:

docker compose down

No se requiere instalar Python ni ninguna otra dependencia; Docker Compose se encarga de ejecutar todo.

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

## Git y trabajo colaborativo

Cada integrante trabajó en su propia rama (feature/...), con commits descriptivos de su avance, y abrió un Pull Request hacia main, revisado y aprobado por otro compañero del equipo antes de mergear.

Ramas utilizadas:
- feature-aplicacion
- feature/docker
- feature/base-datos
- feature/compose
- feature/mejora-interfaz-tareas
- fix/conexion-db

Pull Requests:
- [PR #11 — Docker Compose (servicios web y db)](https://github.com/Stevensgm/mini-proyecto-tareas/pull/11)
- [PR #13 — Base de datos (init.sql)](https://github.com/Stevensgm/mini-proyecto-tareas/pull/13)
- [PR #14 — Interfaz de tareas](https://github.com/Stevensgm/mini-proyecto-tareas/pull/14)
- [PR #16 — Dockerfile](https://github.com/Stevensgm/mini-proyecto-tareas/pull/16)
- [PR #17 — Conexión a PostgreSQL](https://github.com/Stevensgm/mini-proyecto-tareas/pull/17)
- [PR #18 — README del proyecto](https://github.com/Stevensgm/mini-proyecto-tareas/pull/18)

## Persistencia

Se comprobó la persistencia de la siguiente manera:

1. Se crearon tareas desde la interfaz web.
2. Se ejecutó docker compose down (sin -v) y luego docker compose up nuevamente.
3. Se verificó que las tareas creadas anteriormente seguían disponibles en http://localhost:8080.

## Pruebas automatizadas

Para instalar las dependencias de desarrollo y ejecutar las pruebas:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

La suite comprueba las rutas existentes del CRUD y un flujo completo. Las pruebas sustituyen la conexión a PostgreSQL por una base de datos falsa en memoria, por lo que no es necesario levantar Docker para ejecutarlas.

El workflow de GitHub Actions en `.github/workflows/ci.yml` ejecuta la suite al abrir o actualizar un pull request y al enviar cambios a `main` o `master`. Las pruebas de las nuevas funcionalidades se añadirán cuando queden integradas.
