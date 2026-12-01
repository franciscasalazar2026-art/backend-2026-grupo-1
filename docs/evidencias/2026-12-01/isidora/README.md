# Evidencias de la revisión de Isidora

El [informe de revisión](../../../revision-final-2026-12-01.md) explica los cambios, resultados y pendientes del equipo. Se conservan tres comprobaciones distintas:

| Comprobación | Revisión | Resultado y archivos |
| --- | --- | --- |
| Suite local, Python 3.12.10 y PostgreSQL 18 | Código de aplicación/pruebas de `7cd8de2` | 146 aprobadas; cero fallos, errores y omisiones; 87,08%. [Resumen](resumen.json), [salida](pytest.txt), [JUnit](junit.xml), [cobertura](coverage.xml), [Ruff check](ruff-check.txt), [formato](ruff-format.txt). |
| GitHub Actions, Python 3.12 y PostgreSQL 16 | HEAD del PR `76d95fc`, evaluado sobre referencia de merge de GitHub | Mismo total y cobertura; calidad y construcción aprobadas. [Ejecución](https://github.com/franciscasalazar2026-art/backend-2026-grupo-1/actions/runs/46749075592), [resumen](ci/resumen.json), [JUnit](ci/junit.xml), [cobertura](ci/coverage.xml). |
| Docker sobre archivo limpio del commit | `cb6e32c` | HTTP 200, Alembic `f58c122d286f`, doce tablas, datos conservados al recrear solo web y cierre con código cero. [Registro sanitizado](docker-runtime.json). |

El [registro Docker anterior](docker-runtime-76d95fc.json) conserva la comprobación previa al ajuste del cierre de Uvicorn. Ambos proyectos se prepararon con datos ficticios y recursos propios. Los secretos y el buzón privado no se incluyen en las evidencias.

Estos resultados acreditan los commits indicados. La operación institucional en Kubero, su URL y la versión desplegada siguen pendientes; no se deducen de las pruebas locales.
