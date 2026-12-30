# Sesión 53 — Modernización de Workloads Legacy

Laboratorio offline del patrón Strangler Fig para extraer gradualmente la capacidad Catalog de un monolito.

## Objetivo
Demostrar routing determinista entre legacy y servicio nuevo, contract checks mínimos, rollout por porcentaje y rollback mediante kill switch. No despliega recursos Cloud.

## Estructura
- `app/facade.py`: routing determinista y política de rollout.
- `app/backends.py`: implementaciones legacy y modern.
- `tests/test_facade.py`: pruebas de routing, contrato y rollback.
- `ops/rollout-policy.yaml`: umbrales de ejemplo.
- `ops/rollback-runbook.md`: procedimiento operativo.

## Ejecución
Requiere Python 3.11+.

```bash
python -m unittest discover -s sessions/session-53/tests -v
```

## Resultado esperado
Todas las pruebas pasan; con rollout 0% el tráfico usa legacy; con porcentaje >0 el hash estable asigna el tenant al backend; el kill switch fuerza 0% y restaura legacy.

## Seguridad y costos
No se usan credenciales, secretos, servicios externos ni recursos Cloud. Los thresholds son didácticos y deben calibrarse con SLI reales antes de producción. En una implementación real, la autorización se valida en cada backend y el gateway no confía en headers arbitrarios.

## Limpieza
No hay recursos que destruir. Eliminar el directorio de laboratorio si se desea retirar el ejercicio.
