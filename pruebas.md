# Pruebas automatizadas y evidencia

Los resultados de esta revisión y sus pendientes se consolidan en [docs/revision-final-2026-12-01.md](docs/revision-final-2026-12-01.md). Las mediciones conservadas más abajo identifican su fecha y commit; no deben presentarse como resultados de cambios posteriores.

## Resultado del cierre de esta revisión

**146 aprobadas, cero fallos, errores u omisiones y 87,08% de cobertura.** La ejecución local usó Python 3.12.10 y PostgreSQL 18; [GitHub Actions](https://github.com/franciscasalazar2026-art/backend-2026-grupo-1/actions/runs/46749075592) repitió el resultado con PostgreSQL 16 para `76d95fc` y construyó la imagen del PR. Ambas ejecuciones usaron las dependencias fijadas y `-W error`.

Distribución: 28 unitarias, 91 regresiones/contratos HTTP aislados o SQLite, 23 integraciones PostgreSQL y cuatro E2E HTTP real. Los [reportes locales](docs/evidencias/2026-12-01/isidora/resumen.json) y los [reportes descargados de CI](docs/evidencias/2026-12-01/isidora/ci/resumen.json) identifican el alcance y los resultados. Ruff 0.17.6 y la comprobación de formato también aprobaron.

## Preparación

Con Python 3.12, versión de CI y Docker, crea el entorno e instala las dependencias desde la raíz. La base de pruebas puede correr en una instalación local de PostgreSQL o en un contenedor.

```powershell
py -3.12 -m venv .venv
$backendPython = '.\.venv\Scripts\python.exe'
& $backendPython -m pip install -r requirements-dev.txt
$env:JWT_SECRET_KEY = & $backendPython -c "import secrets; print(secrets.token_hex(32))"
$env:RECOVERY_RATE_LIMIT_SECRET = & $backendPython -c "import secrets; print(secrets.token_hex(32))"
```

Las claves anteriores son temporales para la sesión de pruebas y se guardan en variables, sin mostrarlas. No uses secretos del despliegue ni los guardes en reportes.

Para crear una instancia PostgreSQL local desechable con Docker:

```powershell
docker run --rm --detach --name backend-taller-test -p 127.0.0.1:55439:5432 -e POSTGRES_DB=backend_test -e POSTGRES_USER=backend_test -e POSTGRES_PASSWORD=taller-local postgres:15-alpine
docker exec backend-taller-test pg_isready -U backend_test -d backend_test
$env:TEST_POSTGRES_URL = 'postgresql+psycopg2://backend_test:taller-local@127.0.0.1:55439/backend_test'
```

`taller-local` es una contraseña desechable para el contenedor de ejemplo. Espera la confirmación de `pg_isready` antes de ejecutar los tests. Con PostgreSQL sin Docker, crea una base local exclusiva y ajusta la URL. La fixture requiere host local, puerto explícito, credenciales y un nombre distinguible de pruebas, como `backend_test`. El rol de pruebas necesita permiso para crear esquemas en esa base.

## Linter y formato

`requirements-dev.txt` fija `ruff==0.17.6`, por lo que basta instalar ese archivo para obtener la misma versión que utiliza el proyecto. Las reglas quedan versionadas en `ruff.toml`. Los controles verifican el código sin modificarlo:

```powershell
& $backendPython -m ruff check app tests
& $backendPython -m ruff format --check app tests
```

Un resultado distinto de cero debe bloquear la continuación del pipeline. Si se modifica el formato durante el desarrollo, repite ambos controles antes de publicar. Los registros de GitHub Actions deben corresponder al mismo SHA que la ejecución de pruebas y la imagen construida.

## Comandos por nivel

| Nivel | Qué ejecuta | Comando PowerShell |
| --- | --- | --- |
| Unitarias | Reglas, JWT, permisos, servicio aislado y buzón local | `& $backendPython -m pytest -q tests/unit` |
| Regresiones en memoria | Rutas de negocio, JWT y roles, seeder y contrato OpenAPI | `& $backendPython -m pytest -q tests --ignore=tests/integration --ignore=tests/e2e --ignore=tests/unit` |
| Integración | Alembic y transacciones sobre PostgreSQL real | `& $backendPython -m pytest -q tests/integration` |
| E2E | Uvicorn, HTTP externo, JWT y PostgreSQL real | `& $backendPython -m pytest -q tests/e2e` |

Las regresiones en memoria usan SQLite con claves foráneas y reemplazan la conexión. Para las pruebas con PostgreSQL, cada caso ejecuta Alembic en un esquema de nombre único y lo elimina al terminar. E2E arranca Uvicorn en un puerto libre y crea su propio buzón de recuperación. Las cuentas y contraseñas de cada caso se crean en la base de pruebas y se eliminan con el esquema.

Para ejecutar el conjunto y exigir 85% de cobertura de líneas de `app`:

```powershell
if (-not $env:TEST_POSTGRES_URL) { throw 'Configura la base PostgreSQL de pruebas' }
& $backendPython -m pytest -q -W error --cov=app --cov-report=term-missing --cov-report=xml --cov-fail-under=85 --junitxml=pytest-result.xml
```

El informe `coverage.xml` registra la cobertura por archivo. `pytest-result.xml` registra resultados por caso. Se incluye el código que ejecuta el proceso HTTP de Uvicorn. Sin `TEST_POSTGRES_URL`, pytest omite los casos de PostgreSQL y E2E, de modo que ese resultado sirve como comprobación rápida.

## Casos y evidencias

| Nivel | Casos representativos | Evidencia en el repositorio |
| --- | --- | --- |
| Unitarias | Longitud de contraseña, hash, JWT firmado y expirado, propósito incorrecto, roles, intentos y buzón sin filtraciones en logs | [tests/unit](tests/unit) |
| Regresión | CRUD autenticado de clientes y servicios, profesionales, DTO de citas de múltiples servicios, filtros y respuestas OpenAPI | [tests](tests) |
| Integración | Migración limpia, unicidad de correo, relaciones, rollback de citas, refresh rotado y reutilizado, revocación y recuperación concurrente | [tests/integration](tests/integration) |
| E2E acceso y registro | Registro público sin autoasignación de admin, login, creación por personal y consulta protegida, rotación, logout y rechazo de renovación | [Escenarios HTTP](tests/e2e/test_auth_e2e.py) |
| E2E recuperación | Respuesta genérica, recepción en buzón, firma alterada, expiración, propósito incorrecto, uso único, segundo enlace anterior, dos sesiones previas invalidadas y otra cuenta preservada ante ID adicional | [Escenarios HTTP](tests/e2e/test_auth_e2e.py) |
| E2E permisos | Misma escritura comprobada con `401` sin token, `403` con cliente y `201` con admin, seguida de lectura del registro | [Escenarios HTTP](tests/e2e/test_auth_e2e.py) |

El resultado de 43 aprobadas y 1 omitida del [PR #17](https://github.com/franciscasalazar2026-art/backend-2026-grupo-1/pull/17) corresponde a la suite previa al JWT. En `0032403` se midieron 10 aprobadas, 33 fallos, 1 omisión y 49% de cobertura antes de los cambios.

## Resultado histórico del 25 de noviembre de 2026

| Nivel | Aprobadas | Fallidas | Omitidas |
| --- | ---: | ---: | ---: |
| Unitarias | 24 | 0 | 0 |
| Regresiones con SQLite | 65 | 0 | 0 |
| Integración PostgreSQL | 14 | 0 | 0 |
| E2E HTTP | 4 | 0 | 0 |
| **Total** | **107** | **0** | **0** |

La revisión del 25 de noviembre de 2026 pasó el umbral con **87,44% de cobertura de líneas en `app`** e incluyó el proceso Uvicorn de los cuatro E2E. Se ejecutó sobre `256c6bb` con Python 3.13.15, PostgreSQL 18.6 y `-W error`, sin advertencias, fallos, errores u omisiones. Terminó en 35,23 segundos. Se ejecutaron 1441 de 1648 líneas y se conservaron en el cálculo los módulos legados con 0%.

Los [reportes de pytest, JUnit, cobertura y resumen del 25](docs/evidencias/2026-11-25/README.md) permiten comprobar esos conteos históricos. La [lista de cierre de Isidora](docs/cierre-isidora.md) vincula cada tarea del plan con su evidencia de aquella revisión. La [ejecución del 24 de noviembre](docs/evidencias/2026-11-24/README.md) conserva el resultado anterior de 96 pruebas y 87,38%; el 88,26% mencionado previamente sigue sin reproducirse. El [informe de arquitectura y validación](docs/informe-validacion.md) documenta las advertencias de Starlette y la incidencia de arranque. Para equipos lentos se puede definir `$env:E2E_STARTUP_TIMEOUT = '300'`.

La [comprobación Docker complementaria del 26 de noviembre](docs/evidencias/2026-11-26/README.md) utiliza el mismo código `256c6bb`, conserva capturas reales y verifica persistencia al recrear solo la API. Es una comprobación operacional separada de la suite nativa.

## Reporte conservado del 1 de diciembre sobre `7553a96`

La [validación registrada por Francisca](docs/evidencias/2026-12-01/francisca/README.md) identifica el commit `7553a96497ad54b841107270193d48e5557a67e5`. Su JUnit conserva 136 pruebas aprobadas, cero fallos, errores y omisiones; la cobertura registrada es 87,38%. Se distribuyen en 24 unitarias, 85 regresiones, 23 integraciones PostgreSQL y cuatro E2E HTTP.

Después de ese commit se incorporaron cambios de autenticación, rotación, infraestructura y recuperación. Ese reporte es evidencia de `7553a96`, no de la versión posterior. El pipeline ya está versionado en [GitHub Actions](.github/workflows/ci-cd.yml); su resultado verde, los reportes de la revisión final y la construcción deben comprobarse sobre el SHA correspondiente. El [cierre del 1 de diciembre](docs/revision-final-2026-12-01.md) reúne esos resultados y distingue los pendientes de Kubero.
