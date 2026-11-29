# Sesión 40 - Cloud-Native Database Architecture y Distributed Data Patterns

## Objetivo

Convertir decisiones de datos en una baseline verificable para la plataforma multicloud: owner, system of record, consistencia, particionamiento, RPO/RTO, seguridad, observabilidad y costos.

## Ejecutar

```bash
python3 data/validate_data_architecture.py \
  data/data-topology.yaml data/data-policy.yaml
```

Resultado esperado: `CLOUD-NATIVE DATA BASELINE VALID`.

## Prueba negativa

Copie `data-topology.yaml`, cambie temporalmente `reporting.partition_key` a `timestamp` y ejecute el validador contra la copia. Debe detectar una clave monotónica con riesgo de hotspot y devolver código distinto de cero.

## Decisiones principales

- Database-per-service significa ownership exclusivo; no exige un motor físico por servicio.
- Use strong consistency dentro del aggregate y eventual consistency donde el negocio tolere lag.
- Use transactional outbox y consumidores idempotentes para publicar cambios sin dual write.
- Sharding solo después de medir límites; la partition key debe distribuir carga y servir a las consultas dominantes.
- CQRS, event sourcing y multi-region se justifican por SLO, no por moda.

## Seguridad y costos

Acceso privado, workload identity, cifrado, auditoría y least privilege. No guardar secretos ni cadenas de conexión en Git. Retención, backups, réplicas, multi-region y telemetría deben tener owner, propósito y presupuesto.

## Evidencias

Salida positiva y negativa, ADR de consistencia/partition key, diagrama de flujo de datos, RPO/RTO, restore test, dashboard de lag/latencia, explicación de costo y procedimiento de limpieza.

## Limpieza

Elimine solo la copia temporal negativa. Estos artefactos no aprovisionan recursos Cloud.
