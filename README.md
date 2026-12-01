# Backend 2026 — Gestión de citas y servicios

API REST con FastAPI y SQLAlchemy para administrar clientes, servicios, profesionales y citas de un centro de atención.

## Equipo

| Integrante | Área |
|---|---|
| Camila Fuentes | Modelos ORM, relaciones y migraciones |
| Emily Jara | Clientes y servicios |
| Francisca Alvarado | Profesionales, reservas y reglas de agenda |
| Francisca Salazar | Integración e infraestructura |
| Isidora Valverde | Pruebas automatizadas y documentación |

## Arquitectura

- `app/main.py` crea la aplicación y registra los routers.
- `app/presentation/routers/` contiene los endpoints y las dependencias de autenticación.
- `app/presentation/schemas/dtos/` define los DTO y la validación de entrada y salida.
- `app/application/services/` coordina los casos de uso.
- `app/domain/` contiene entidades y reglas como la política de contraseña.
- `app/infrastructure/models/` contiene los modelos SQLAlchemy.
- `app/infrastructure/repositories/` implementa la persistencia y las transacciones.
- `app/infrastructure/database.py` configura la conexión PostgreSQL desde variables de entorno.
- `migrations/` contiene las migraciones Alembic.
- `scripts/seed.py` agrega datos conectados de demostración de forma repetible.
- `tests/` incluye unitarias, regresiones con SQLite, integración PostgreSQL y E2E por HTTP.
- El modelo conceptual y relacional se describe en [`docs/diagrama-entidades.md`](docs/diagrama-entidades.md).
- La revisión de imports, módulos legados y mappers está en [`docs/revision-arquitectura.md`](docs/revision-arquitectura.md).
- El [cierre del 1 de diciembre](docs/revision-final-2026-12-01.md) reúne las comprobaciones y pendientes de esta revisión. Los informes anteriores se conservan con su fecha y commit.
- La revisión de `76d95fc` aprobó **146 pruebas y 87,08% de cobertura**, Ruff, formato y construcción Docker en [GitHub Actions](https://github.com/franciscasalazar2026-art/backend-2026-grupo-1/actions/runs/46749075592). El cierre conserva los reportes y distingue ese resultado de los pendientes de Kubero.
- La comprobación del plan asignado a Isidora está en [`docs/cierre-isidora.md`](docs/cierre-isidora.md). Las [107 pruebas y 87,44% del 25 de noviembre](docs/evidencias/2026-11-25/README.md) corresponden a `256c6bb`; las [136 pruebas y 87,38% registradas el 1 de diciembre](docs/evidencias/2026-12-01/francisca/README.md) corresponden a `7553a96`. Ninguna de esas mediciones acredita por sí sola los cambios posteriores.
- Las [capturas y comprobación Docker del 26 de noviembre](docs/evidencias/2026-11-26/README.md) muestran Swagger, salud, contenedores, PostgreSQL y persistencia de esa misma revisión en un entorno complementario.

## Requisitos

- Python 3.12, versión utilizada por CI y por la imagen Docker.
- Para ejecutar la aplicación: Docker Desktop con Docker Compose, o una instancia PostgreSQL disponible.
- Para ejecutar las pruebas: dependencias de `requirements-dev.txt`.

## Ejecutar con Docker Compose

Desde una copia limpia, prepara un `.env` privado. Este bloque copia la plantilla solo si el archivo todavía no existe y reemplaza las claves de ejemplo por dos secretos aleatorios distintos, sin mostrarlos en pantalla:

```powershell
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    @'
from pathlib import Path
import secrets
p = Path('.env')
text = p.read_text(encoding='utf-8')
text = text.replace('cambiar-por-clave-secreta-segura-de-al-menos-32-caracteres', secrets.token_hex(32))
text = text.replace('REEMPLAZAR_POR_UN_SECRETO_ALEATORIO_DE_64_CARACTERES', secrets.token_hex(32))
p.write_text(text, encoding='utf-8')
'@ | py -3.12 -
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo preparar .env; completa ambas claves antes de iniciar' }
}

docker compose config --quiet
docker compose up -d --build
docker compose ps
docker compose logs --tail=50 web
```

Si `.env` ya existe, conserva sus valores y comprueba que incluya `JWT_SECRET_KEY` y `RECOVERY_RATE_LIMIT_SECRET` privados, sin las cadenas de ejemplo. Compose usa `postgres` como usuario y contraseña y `backend_db` como nombre de base por defecto para el entorno local; cambia `DB_USER`, `DB_PASSWORD` y `DB_NAME` al preparar otro entorno. No subas `.env` al repositorio.

El comando inicia los tres servicios: PostgreSQL, API y Adminer. `web` espera que la base esté saludable y `entrypoint.sh` ejecuta `alembic upgrade head` antes de iniciar Uvicorn. No es necesario repetir la migración como paso de arranque. Puedes consultar la revisión con `docker compose exec web alembic current` y cargar datos de demostración con `docker compose exec web python -m scripts.seed`.

- Swagger UI: <http://127.0.0.1:8000/docs>
- Esquema OpenAPI: <http://127.0.0.1:8000/openapi.json>
- Adminer: <http://127.0.0.1:8080>, servidor `db` y los datos locales definidos para PostgreSQL.

El buzón de recuperación de Compose se guarda dentro de `web`, en `/tmp/recovery-mail`, para demostración controlada. No se publica por HTTP ni se incluye en capturas. El canal y su acceso en Kubero deben configurarse y comprobarse por separado.

Para detener los contenedores sin eliminar los datos persistidos:

```powershell
docker compose down
```

Para revisar el arranque usa `docker compose logs web`. El volumen conserva los datos de PostgreSQL.

## Ejecutar localmente sin Docker

Prepara primero `.env` con el bloque de generación de claves de la sección anterior. Ese paso también se utiliza si PostgreSQL se ejecuta sin Docker.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

Completa `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` y `DB_PASSWORD` en `.env`. Si el archivo ya existía, reemplaza cualquier marcador de `JWT_SECRET_KEY` y `RECOVERY_RATE_LIMIT_SECRET` por valores aleatorios privados. Para ensayar recuperación en local, asigna `RECOVERY_MAIL_DIR` a una carpeta privada fuera del repositorio. Sin Docker, aplica las migraciones antes de iniciar la API.

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

La raíz `GET /` comprueba disponibilidad. Para preparar datos de demostración, usa `.\.venv\Scripts\python.exe -m scripts.seed` sobre una base local de desarrollo.

### Cuentas de demostración local

Después de aplicar las migraciones, ejecuta el seeder en esa misma base y abre Swagger en `/docs`. Las dos cuentas ficticias son:

| Rol | Correo | Contraseña de demostración |
| --- | --- | --- |
| Admin | `admin.demo@example.com` | `AdminDemo2026!` |
| Cliente | `cliente.demo@example.com` | `ClienteDemo2026!` |

En `POST /auth/login`, envía `email` y `password`. Copia únicamente el `access_token` a **Authorize** para consultar `/auth/me` y las operaciones protegidas. Una escritura de `/clientes` con cliente devuelve `403`; la misma petición con admin permite crear el recurso. El registro público siempre crea un cliente aunque se envíe `rol: admin`.

Estas credenciales corresponden al seeder local en una base nueva. Las pruebas generan cuentas independientes y verifican el login HTTP de ambas cuentas demo, sus roles y la ausencia de contraseña y hash en los perfiles. Si existe una cuenta demo antigua con correo `@example.test` y el correo actual está libre, el seeder actualiza únicamente su correo a `@example.com`: conserva ID, hash, rol, estado y sesiones. Si el correo actual ya está ocupado, conserva ambas cuentas y no las fusiona. No restablece contraseñas ni privilegios de cuentas existentes. Una base nueva contiene dos usuarios y repetir el seeder no agrega duplicados.

La política implementada exige al menos 12 caracteres tanto en registro como en recuperación. El plan describe además mezcla de caracteres; esa condición adicional requiere acordar el contrato con el equipo, pues el código y la pauta de 5.5 revisados exigen la longitud mínima. Las claves demo cumplen ambas descripciones.

## Pruebas automatizadas

`requirements-dev.txt` fija Ruff en `0.17.6`; instala esa versión junto con las dependencias de pruebas. Las reglas están en `ruff.toml`. Desde el entorno del proyecto, ejecuta los mismos controles que utiliza CI:

```powershell
.\.venv\Scripts\python.exe -m ruff check app tests
.\.venv\Scripts\python.exe -m ruff format --check app tests
```

Las unitarias y las regresiones HTTP en memoria se pueden ejecutar sin PostgreSQL.

Las pruebas completas requieren `TEST_POSTGRES_URL` hacia una base PostgreSQL local de pruebas. Cada caso de integración o E2E crea un esquema nuevo, aplica Alembic y elimina ese esquema al terminar. E2E levanta Uvicorn en un puerto local y envía solicitudes por HTTP.

```powershell
$backendPython = '.\.venv\Scripts\python.exe'
& $backendPython -m pytest -q tests/unit
& $backendPython -m pytest -q tests --ignore=tests/unit --ignore=tests/integration --ignore=tests/e2e

if (-not $env:TEST_POSTGRES_URL) { throw 'Configura TEST_POSTGRES_URL según pruebas.md' }
& $backendPython -m pytest -q tests/integration
& $backendPython -m pytest -q tests/e2e
& $backendPython -m pytest -q --cov=app --cov-report=term-missing --cov-report=xml --cov-fail-under=85
```

La preparación de PostgreSQL, los casos por nivel y el resultado medido están en [`pruebas.md`](pruebas.md). La tabla de hallazgos y comprobaciones está en [`docs/retroalimentacion.md`](docs/retroalimentacion.md).

Los [comandos por nivel y reportes](pruebas.md) distinguen las unitarias, la integración PostgreSQL y los E2E HTTP. El [cierre actual](docs/revision-final-2026-12-01.md) y la [matriz de rúbrica](docs/matriz-evidencias-rubrica.md) indican qué comprobaciones corresponden a cada commit. Las [capturas Docker del 26](docs/evidencias/2026-11-26/README.md) y el [informe de validación anterior](docs/informe-validacion.md) son antecedentes históricos. Para arranques E2E lentos puede definirse `E2E_STARTUP_TIMEOUT` en segundos. El valor predeterminado es 60 y admite valores mayores que cero y hasta 300.

## Endpoints registrados

La documentación interactiva de Swagger muestra los parámetros, DTO y códigos de respuesta descritos por la API.

| Recurso | Operaciones principales |
|---|---|
| `/clientes` | Listar, crear, consultar por ID, actualizar y eliminar |
| `/servicios` | Listar, crear, consultar por ID, actualizar, desactivar y restaurar |
| `/citas` | Listar, crear, consultar por ID, actualizar y eliminar |
| `/profesionales` | CRUD y asignación de servicios |
| `/auth` | Registro, login, usuario actual, renovación, logout y recuperación |

Los errores de validación y negocio pueden responder con `400`, `404`, `409` o `422` según el endpoint. El `DELETE` de servicios realiza un borrado lógico.

## Flujo de autenticación y recuperación

1. `POST /auth/registro` crea una cuenta con rol `cliente` y contraseña de al menos 12 caracteres. Para una demostración local puedes usar `demo@example.com` y una contraseña exclusiva de prueba. Los tests generan sus propios datos y crean el personal autorizado en la base desechable.
2. `POST /auth/login` devuelve un access JWT y un refresh opaco. Envía `Authorization: Bearer <access_token>` al consultar `/auth/me` o utilizar una operación protegida. Los endpoints de clientes exigen autenticación para lectura y rol `admin` o `recepcionista` para escritura. Las escrituras de servicios requieren `admin`. Una credencial ausente o inválida devuelve `401`. Un rol insuficiente devuelve `403`.
3. `POST /auth/refresh` rota el refresh y `POST /auth/logout` lo revoca. Ambos reciben `{"refresh_token": "…"}`. El access ya emitido conserva su vigencia hasta expirar salvo que se invalide su versión al cambiar la contraseña.
4. `POST /auth/forgot-password` recibe `{"email": "demo@example.com"}` y devuelve `200` con el mismo mensaje para ambas situaciones. En el taller, la aplicación deposita el token de una cuenta activa en el buzón local configurado.
5. `POST /auth/reset-password` recibe `{"token": "…", "nueva_password": "…"}`. Un único cambio confirma el consumo, el nuevo hash y la revocación de las sesiones previas. Reutilizar el mismo JWT devuelve `400` y otro enlace emitido antes del cambio devuelve `401`.

El buzón de archivos sirve para pruebas locales. El pipeline está versionado en [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml): comprueba Ruff, formato y la suite con cobertura mínima del 85%, y condiciona la construcción/publicación en GHCR al éxito de calidad. Su presencia no acredita una ejecución verde; los resultados y enlaces del commit revisado se registran en el [cierre actual](docs/revision-final-2026-12-01.md).

## Despliegue y Operación en Kubero UCT

- **Pipeline / Aplicación:** `backend-2026-grupo-1` / `backend` (Fase: `Producción`)
- **URL Pública HTTPS (Swagger UI):** [https://backend-g1.inf.uct.cl/docs](https://backend-g1.inf.uct.cl/docs) (esquema en [https://backend-g1.inf.uct.cl/openapi.json](https://backend-g1.inf.uct.cl/openapi.json))
- **Imagen desplegada (GHCR):** `ghcr.io/franciscasalazar2026-art/backend-2026-grupo-1:latest` (validada mediante `.github/workflows/ci-cd.yml` antes de su publicación)
- **Persistencia y migraciones:** Addon PostgreSQL institucional (`backend-postgres`, BD `backend_citas`). Al iniciar el contenedor, `entrypoint.sh` espera disponibilidad de la base de datos y ejecuta `alembic upgrade head` sin borrar tablas ni datos existentes.
- **Canal de recuperación y variables en producción:** Configurado mediante variables de entorno privadas en Kubero (sin secretos en el repositorio ni en logs).
- **Procedimiento de reversión (Rollback):**
  1. Identificar el tag aprobado anterior en GHCR (`sha-<commit-anterior>` o `v1.0`).
  2. Revertir el commit problemático en `main` (`git revert <commit>`) para que CI publique la revisión estable o apuntar a ese tag.
  3. Reiniciar la aplicación en Kubero (`Acciones -> Reiniciar`) y comprobar disponibilidad en `GET /` y `/docs`.
  4. *Compatibilidad con migraciones:* Si la revisión revertida introdujo cambios de esquema incompatibles hacia atrás, ejecutar `alembic downgrade -1` de forma controlada antes de bajar la versión de la API.

### Flujo de una Solicitud
`Petición HTTP` ➔ `Router (Presentación)` ➔ `Servicio (Aplicación)` ➔ `Repositorio / ORM (Infraestructura)` ➔ `Base de Datos` ➔ `Respuesta DTO`
