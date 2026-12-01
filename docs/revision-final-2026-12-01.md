# Revisión de backend del 1 de diciembre de 2026

Responsable de esta revisión: Isidora Valverde.

Se revisaron el estado integrado de `main` (`63c8d78`), los registros de GitHub Actions, *Proyecto_Backend_Entrega_Final.docx (1).pdf* y *Plan de trabajo Backend.pdf*. Los documentos de noviembre y el reporte anterior de Francisca se conservan como antecedentes de sus propios commits.

## Errores encontrados y correcciones

La [ejecución fallida de `63c8d78`](https://github.com/franciscasalazar2026-art/backend-2026-grupo-1/actions/runs/46745442063) aprobó Ruff y formato. Falló en dos pruebas: recuperación devolvía `debug_token: null` además de `mensaje`, y el mensaje de reutilización de refresh contenía caracteres mal codificados. El resultado fue 134 aprobadas y dos fallidas; la construcción quedó bloqueada por su dependencia del trabajo de calidad.

| Problema | Corrección | Comprobación |
| --- | --- | --- |
| Mensajes como `ReutilizaciÃ³n` | Texto UTF-8 correcto en `AuthServicio`. | La prueba de reutilización de refresh vuelve a reconocer el error esperado. |
| Campo de recuperación agregado a respuestas comunes | `MensajeResponse` contiene solo `mensaje`; `RecuperacionResponse` es exclusivo de recuperación y omite valores nulos. | Regresiones HTTP y E2E comprueban el contrato. |
| Pruebas dependientes del entorno local | HMAC de prueba explícito; E2E genera su propia clave y fija entorno y flags. | Pruebas reproducibles sin reutilizar secretos del despliegue. |
| Construcción apuntaba a `./dockerfile` | Ruta corregida a `./Dockerfile`, respetando mayúsculas en Linux. | El workflow construye en PR; publica en GHCR solo en push a main o etiquetas. |
| CI sin reportes descargables | JUnit y cobertura XML como artefactos de Actions, incluso si falla la suite. | Configuración versionada y resultados por ejecución. |
| `.env.example` con codificación incompatible con UTF-8 | Plantilla UTF-8 y valores explícitos para producción y entrega de tokens. | Arranque documentado probado en carpeta temporal y `docker compose config --quiet`. |
| Instrucciones y diagrama anteriores a los cambios | README, pruebas, infraestructura, matriz y tabla de límites actualizados. | Enlaces y sintaxis de comandos revisados. |

El modo de demostración por JSON se conserva únicamente cuando se configuran ambas condiciones: `APP_ENV=development` y `RECOVERY_TOKEN_RETURN_IN_RESPONSE=true`. En producción no se entrega el token aunque el segundo flag esté activo. El canal normal de pruebas sigue siendo el buzón privado. Sus contenidos no deben publicarse como evidencia.

## Validación local ejecutada

Las comprobaciones del código de aplicación y pruebas corresponden a `7cd8de2753b75fd52d7377505750bfe75d8fd083`. Después se corrigió la codificación de la plantilla de entorno en `6c08a08`; esa preparación se comprobó por separado, sin cambiar la aplicación ni sus pruebas.

Entorno: Python 3.12.10, dependencias fijadas en `requirements-dev.txt`, FastAPI 0.162.0, Starlette 1.10.0, SQLAlchemy 2.1.6 y Ruff 0.17.6. PostgreSQL 18 se preparó en una instancia local exclusiva de pruebas. Cada integración/E2E aplicó Alembic en un esquema desechable; no se utilizaron datos del equipo.

| Grupo | Aprobadas | Fallos | Errores | Omitidas |
| --- | ---: | ---: | ---: | ---: |
| Unitarias | 28 | 0 | 0 | 0 |
| Regresiones y contratos HTTP con dependencias aisladas/SQLite | 91 | 0 | 0 | 0 |
| Integración PostgreSQL | 23 | 0 | 0 | 0 |
| E2E HTTP real | 4 | 0 | 0 | 0 |
| **Total** | **146** | **0** | **0** | **0** |

La cobertura de líneas fue **87,08%**: 1.544 de 1.773 líneas. Se utilizó `-W error`, por lo que una advertencia habría hecho fallar la ejecución. Ruff check y Ruff format en modo de verificación también terminaron con código cero. La salida de pytest registra 59,87 segundos; el proceso completo medido por el verificador, incluyendo reportes, duró 64,438 segundos.

Los reportes están en [salida de pytest](evidencias/2026-12-01/isidora/pytest.txt), [JUnit](evidencias/2026-12-01/isidora/junit.xml), [cobertura XML](evidencias/2026-12-01/isidora/coverage.xml), [resumen](evidencias/2026-12-01/isidora/resumen.json), [Ruff check](evidencias/2026-12-01/isidora/ruff-check.txt) y [Ruff format](evidencias/2026-12-01/isidora/ruff-format.txt).

Para repetir desde la raíz, con el entorno instalado y `TEST_POSTGRES_URL` configurada según [pruebas.md](../pruebas.md):

```powershell
.\.venv\Scripts\python.exe -m ruff check app tests
.\.venv\Scripts\python.exe -m ruff format --check app tests
.\.venv\Scripts\python.exe -m pytest -q -W error --cov=app --cov-report=term-missing --cov-report=xml:coverage.xml --cov-fail-under=85 --junitxml=pytest-result.xml
```

También se ejecutó el bloque de preparación del README en una carpeta temporal: generó dos claves independientes, conservó un `.env` existente en una segunda ejecución y produjo una configuración Compose válida. No se modificó un `.env` real del equipo.

## Estado de los requisitos y pendientes del equipo

| Área | Estado de esta revisión | Trabajo restante |
| --- | --- | --- |
| Ruff y formato | Aprobados localmente. | Conservar el resultado de CI de la revisión publicada. |
| Unitarias, integración y E2E; cobertura mínima | 146 aprobadas, sin omisiones; 87,08%. | Repetir automáticamente en CI al integrar. |
| Recuperación y permisos | Regresiones y E2E aprobados; límite por correo/IP implementado. | Operar el flujo y el canal privado en el entorno de la presentación. |
| Docker y configuración | Dockerfile y Compose presentes; configuración de copia limpia comprobada. | Vincular la construcción y operación al commit final; las capturas de noviembre siguen siendo históricas. |
| CI y construcción | Pipeline corregido; la publicación depende de calidad. El fallo real inicial acredita que los errores bloquean la continuación. | Registrar la ejecución verde y la imagen aprobada. |
| Kubero UCT | **Pendiente**. Isidora confirmó que el equipo todavía no termina el despliegue. | URL HTTPS, revisión o digest validado, variables privadas, salud/logs, persistencia y procedimiento de reversión. |
| Entregas I y II y retroalimentación | Existe registro técnico y matriz de requisitos. | Confirmar las observaciones originales del docente y la correspondencia P1–P7, sin inventar observaciones. |
| Git del equipo | Aportes de esta revisión organizados en commits temáticos y PR. | Verificar al menos cinco aportes significativos y PR por integrante; crear `v1.0` cuando la versión final esté integrada y validada. |
| Presentación | Hay material de apoyo técnico. | Completar hasta quince diapositivas y ensayar los diez minutos de exposición/demostración; todas deben poder operar el proyecto. |

La [matriz de rúbrica](matriz-evidencias-rubrica.md) conserva el detalle por criterio. No se marca Kubero como cumplido por tener Docker funcionando en el computador.

## Arquitectura revisada

Se conservan presentación, aplicación, dominio e infraestructura. Los mappers de clientes, profesionales y servicios participan en los repositorios activos. Los módulos antiguos `app/schemas/schemas.py` y `app/repositories/database.py` siguen fuera del recorrido HTTP revisado; su baja cobertura no justifica eliminarlos sin confirmar consumidores externos.

Persisten mejoras de diseño: autenticación importa adaptadores concretos de infraestructura, `obtener_servicio` de profesionales devuelve un modelo ORM y algunas reglas de citas permanecen en el repositorio. La excepción común ya se extrajo a `app/application/puertos/excepciones.py` y se retiró `respaldo_capas_citas/`. No se mezcló una refactorización amplia con las correcciones de CI. La [revisión de arquitectura histórica](revision-arquitectura.md) detalla los riesgos y las pruebas necesarias para esos cambios.
