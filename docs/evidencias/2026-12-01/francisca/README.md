# Evidencias de validación - Francisca Alvarado

**Fecha:** 1 de diciembre de 2026  
**Responsable:** Francisca Alvarado  
**Rama:** feature/fran-documentacion-validacion  
**Commit validado:** 7553a96497ad54b841107270193d48e5557a67e5

## Entorno de ejecución

- Sistema operativo: Windows.
- Python: 3.13.14.
- Base de datos de pruebas: PostgreSQL 15, en contenedor Docker.
- Framework de pruebas: pytest.
- Advertencias: tratadas como errores mediante `-W error`.

## Resultados

| Tipo de prueba | Aprobadas |
|---|---:|
| Unitarias | 24 |
| Regresión | 85 |
| Integración PostgreSQL | 23 |
| E2E HTTP | 4 |
| **Total** | **136** |

- Pruebas fallidas: 0.
- Cobertura de código: 87,38 %.
- Cobertura mínima exigida: 85 %.
- Duración de la ejecución completa: 67,51 segundos.

## Archivos de evidencia

- `pytest.txt`: salida de la ejecución completa.
- `junit.xml`: resultados individuales de las pruebas.
- `coverage.xml`: informe de cobertura.

## Observaciones

La ejecución E2E requirió configurar `RECOVERY_RATE_LIMIT_SECRET` en el entorno local. Se generó una clave temporal para las pruebas, sin incorporarla a los archivos versionados.

La ejecución completa finalizó correctamente con 136 pruebas aprobadas y superó el umbral de cobertura establecido.
