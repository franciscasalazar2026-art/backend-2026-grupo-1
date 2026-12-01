
# Guía y Documentación de Infraestructura Docker

Este documento describe la arquitectura de contenedores y los procedimientos de ejecución del backend desarrollado con FastAPI y PostgreSQL.

## 1. Componentes del entorno

- **FastAPI:** Servicio backend desarrollado en Python y ejecutado mediante Uvicorn.
- **Python 3.12:** Versión utilizada como imagen base para la aplicación.
- **PostgreSQL 15:** Base de datos relacional para clientes, citas, servicios, profesionales y usuarios.
- **Alembic:** Herramienta de migraciones ejecutada automáticamente al iniciar el contenedor web.
- **Adminer:** Interfaz web para administrar la base de datos PostgreSQL.

## 2. Archivos de infraestructura

1. `Dockerfile`: Define la construcción de la imagen de FastAPI, instala dependencias del sistema y paquetes Python.
2. `docker-compose.yml`: Orquesta los servicios web, db y adminer.
3. `.dockerignore`: Excluye archivos innecesarios o sensibles del contexto de construcción.
4. `entrypoint.sh`: Espera la disponibilidad de PostgreSQL, ejecuta las migraciones Alembic e inicia FastAPI.
5. `.env.example`: Plantilla de variables de entorno necesarias para configurar el proyecto.

## 3. Servicios y puertos

| Servicio | Puerto local | Puerto interno |
|---|---:|---:|
| FastAPI | 8000 | 8000 |
| PostgreSQL | 5433 | 5432 |
| Adminer | 8080 | 8080 |

### Acceso a los servicios

- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- OpenAPI: http://localhost:8000/openapi.json
- Adminer: http://localhost:8080

Para conectar Adminer a PostgreSQL desde Docker se utiliza el servidor `db`.

## 4. Inicio de la infraestructura

Desde PowerShell, en la raíz del proyecto:

```powershell
docker compose config --quiet
docker compose up -d --build
docker compose ps
```

## 5. Verificación y monitoreo

Consultar los registros de FastAPI:

```powershell
docker compose logs --tail=50 web
```

Consultar el estado de PostgreSQL:

```powershell
docker compose exec db pg_isready -U postgres
```

Consultar la revisión actual de Alembic:

```powershell
docker compose exec web alembic current
```

## 6. Migraciones de base de datos

Las migraciones se ejecutan automáticamente mediante `entrypoint.sh` al iniciar el servicio web.

Para consultar el estado:

```powershell
docker compose exec web alembic current
```

Para ejecutar manualmente las migraciones:

```powershell
docker compose exec web alembic upgrade head
```

## 7. Persistencia de datos

PostgreSQL utiliza un volumen Docker denominado:

`backend-2026-grupo-1_postgres_data`

Este volumen almacena los datos de la base de datos y permite conservarlos al reiniciar o recrear el contenedor.

**Importante:** No utilizar `docker compose down -v` si se desea conservar la información almacenada.

## 8. Detención de servicios

Para detener los contenedores sin eliminar los volúmenes:

```powershell
docker compose down
```

Para iniciar nuevamente:

```powershell
docker compose up -d
```

## 9. Configuración de variables de entorno

Las credenciales y parámetros sensibles se configuran mediante el archivo `.env`, que no debe subirse al repositorio.

El proyecto incluye `.env.example` como plantilla de configuración.
