# Sesión 41 - Secrets, Key Management y Cryptographic Architecture

## Objetivo

Definir y validar el ciclo de vida de keys, secrets y certificates para la plataforma multicloud, priorizando workload identity y credenciales efímeras.

## Ejecutar

    python3 security/validate_crypto_baseline.py \
      security/cryptographic-assets.yaml security/cryptographic-policy.yaml

Resultado esperado: CRYPTOGRAPHIC SECURITY BASELINE VALID.

## Prueba negativa

Copie cryptographic-assets.yaml, cambie temporalmente database-credential.rotation_days a 0 y ejecute el validador. Debe rechazar el asset por rotación inválida.

## Principios

- Identity primero: OIDC, IAM roles, Pod Identity y Managed Identities antes que secretos.
- Keys, secrets y certificates no son equivalentes y requieren políticas distintas.
- Envelope encryption separa data encryption keys de key encryption keys.
- Rotar incluye actualizar consumidores, verificar y retirar la versión anterior con seguridad.
- Firmar y atestar artefactos; verificar antes de desplegar.

## Evidencias

Salida positiva/negativa, inventario y owners, diagrama de envelope encryption, policy de acceso, evidencia de rotación, alertas de expiración, audit logs, firma/provenance y runbook de compromiso.

## Limpieza

Elimine solo la copia negativa. No exporte material criptográfico ni incluya secretos reales.
