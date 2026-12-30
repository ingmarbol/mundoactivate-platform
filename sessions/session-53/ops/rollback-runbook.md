# Rollback runbook — Catalog

1. Confirmar alerta y correlacionar request-id/trace-id en facade y ambos backends.
2. Activar kill switch: `enabled=false`, `percentage=0`.
3. Verificar que las nuevas solicitudes regresan a LegacyCatalog.
4. Confirmar 5xx y p95 dentro del baseline durante 10 minutos.
5. Congelar el siguiente stage y abrir incidente/cambio.
6. Revisar contratos, identidad, latencia, pools y dependencias antes de reintentar.
7. No revertir esquema de base de datos si ya existen escrituras incompatibles; aplicar el plan expand–migrate–contract y reconciliación.

## Criterios de salida
- Error rate dentro del SLO.
- No hay pérdida ni duplicación de escrituras.
- Trazas y logs correlacionados.
- Owner de negocio y operación notificados.
