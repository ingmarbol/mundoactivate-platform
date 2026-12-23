# Session 50 - Incident management, game days and automated remediation

## Objective

Validate a multicloud incident-response contract for learning-api across AWS
and Azure. The contract covers severity, user impact, command roles, response
objectives, communications, guarded automation, immutable rollback, evidence,
SLO recovery, security verification, postmortem and cleanup.

## Test

Run:

python3 incident/validate_incident.py incident/incident.yaml incident/policy.yaml incident/evidence.json

Expected: RESULT: MULTICLOUD INCIDENT RESPONSE GATE APPROVED.

## Negative test

Copy evidence.json to a temporary file and set communication_updates_sent to
false. Validation must fail with FAIL incident evidence is incomplete.

## Evidence

- Incident timeline, severity, impact and assigned roles.
- CloudWatch/Azure Monitor alert and SLO burn-rate context.
- AWS OpsItem/EventBridge or Azure Action Group/runbook execution identifier.
- Internal update messages and stakeholder decision log.
- Metrics, traces, logs, deployment revision and rollback result.
- MTTA, mitigation time, recovery time and SLO verification.
- Postmortem actions, owners, due dates and cleanup verification.

## Security and cost

Use AWS IAM or Azure RBAC/Managed Identity with least privilege. Start automation
in advisory/read-only mode, allow only bounded and reversible write actions, and
require approval for high-impact remediation. Never disable encryption, logging,
backup, admission policy or security monitoring. Paging, telemetry, automation
execution, duplicate capacity and external incident tools can incur cost.

## Cleanup

Close only after SLO and security verification. Retain audit and incident
evidence according to policy. Remove temporary game-day resources, revoke
temporary access, close stale OpsItems/tickets, and verify no orphaned workloads,
volumes, public IPs or automation webhooks remain.
