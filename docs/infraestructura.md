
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

Desde una copia limpia, completa primero la sección [Ejecutar con Docker Compose del README](../README.md#ejecutar-con-docker-compose). Allí se copia `.env.example` solo cuando `.env` no existe y se generan dos claves privadas aleatorias, una para JWT y otra para el límite de recuperación, sin imprimirlas. Un `.env` existente se conserva: revisa que incluya `JWT_SECRET_KEY` y `RECOVERY_RATE_LIMIT_SECRET` sin los marcadores de la plantilla. Las claves y el archivo real no se versionan.

Configura los datos locales de PostgreSQL mediante `DB_USER`, `DB_PASSWORD` y `DB_NAME`. Los valores predeterminados de Compose son `postgres`, `postgres` y `backend_db`; corresponden al entorno local. Desde PowerShell, en la raíz del proyecto:

```powershell
docker compose config --quiet
docker compose up -d --build
docker compose ps
docker compose logs --tail=50 web
```

`up -d --build` inicia `db`, `web` y `adminer`. PostgreSQL debe superar su healthcheck antes de iniciar la API. El entrypoint de `web` espera la conexión, ejecuta `alembic upgrade head` e inicia Uvicorn. La construcción usa el archivo `Dockerfile`, respetando la mayúscula también en Linux.

Para preparar datos ficticios en esa misma base:

```powershell
docker compose exec web python -m scripts.seed
```

El seeder es repetible y no debe utilizarse para sustituir datos o contraseñas reales de un despliegue.

## 5. Verificación y monitoreo

Consultar los registros de FastAPI:

```powershell
docker compose logs --tail=50 web
```

Consultar el estado de PostgreSQL:

```powershell
docker compose exec db sh -c 'pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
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

PostgreSQL utiliza el volumen lógico `postgres_data`. Compose forma su nombre efectivo a partir del nombre del proyecto, normalmente:

`<nombre-del-proyecto>_postgres_data`

Este volumen almacena los datos de la base de datos y permite conservarlos al reiniciar o recrear el contenedor.

Para comprobar persistencia de la revisión que se vaya a entregar, registra conteos de datos ficticios, recrea solo `web` con `docker compose up -d --force-recreate web` y repite las consultas. Conserva el commit y los resultados antes y después. Las capturas del 26 de noviembre acreditan ese procedimiento para `256c6bb`, no para cualquier cambio posterior.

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

Compose entrega las claves a la API desde ese entorno. El canal local de recuperación escribe en `/tmp/recovery-mail`, dentro de `web`; no está publicado por HTTP ni persiste si se elimina ese contenedor. Es un buzón de demostración, no evidencia de entrega de correo en Kubero. Su contenido incluye tokens y debe mantenerse privado.

## 10. Calidad y construcción automatizada

`requirements-dev.txt` fija `ruff==0.17.6`; las reglas están en `ruff.toml`. Con el entorno del proyecto instalado, los controles de calidad son:

```powershell
.\.venv\Scripts\python.exe -m ruff check app tests
.\.venv\Scripts\python.exe -m ruff format --check app tests
```

El [pipeline](../.github/workflows/ci-cd.yml) ejecuta los controles en pull requests a `main` y en los eventos configurados de push. Prepara PostgreSQL de pruebas, ejecuta la suite con cobertura mínima del 85% y condiciona la construcción y publicación en GHCR al éxito del trabajo de calidad. Las pruebas unitarias, de integración y E2E HTTP y sus comandos están en [pruebas.md](../pruebas.md).

Los resultados se deben vincular al SHA que ejecutó GitHub Actions. Una configuración versionada o una medición local antigua no equivalen a un pipeline verde. El [cierre del 1 de diciembre](revision-final-2026-12-01.md) conserva el diagnóstico, los resultados reales y los pendientes de esta revisión.

## 11. Operación institucional pendiente

Para cerrar el despliegue en Kubero UCT falta registrar la URL HTTPS real, el nombre de aplicación, el commit/tag o digest desplegado y el enlace a sus controles aprobados. También deben comprobarse secretos, canal de recuperación privado, salud, logs sin credenciales y conservación de datos al reiniciar la API.

La reversión debe indicar la imagen anterior validada que se restauraría y su compatibilidad con el esquema existente. No se debe asumir que cambiar la imagen revierte automáticamente las migraciones. La URL, el procedimiento y las comprobaciones institucionales se incorporarán cuando exista evidencia; las direcciones localhost de esta guía corresponden al entorno local.
