# Session 49 - Chaos Engineering and multicloud resilience testing

## Objective

Validate a bounded pod-loss experiment for the `learning-api` service on EKS and
AKS. The experiment links a testable hypothesis, user-centric steady state,
explicit targets, abort conditions, RTO, observability, approval, evidence and
cleanup.

## Test

Run:

`python3 chaos/validate_chaos.py chaos/experiment.yaml chaos/policy.yaml chaos/evidence.json`

Expected: `RESULT: MULTICLOUD CHAOS EXPERIMENT APPROVED`.

## Negative test

Copy `evidence.json` to a temporary file and set `p95_latency_ms` to `900`.
Validation must fail with `FAIL abort: latency breached` because the experiment
abort threshold is 600 ms.

## Evidence

- Approved experiment contract and change ticket.
- AWS FIS or Azure Chaos Studio run identifier.
- Before/during/after SLI dashboards and OpenTelemetry trace correlation.
- Abort decision, incident timeline and recovery-time measurement.
- Kubernetes replicas, events and rollout state after recovery.
- Rollback, security-control and cleanup verification.

## Security and cost

Use least-privilege AWS IAM or Azure RBAC/Managed Identity. Do not store secrets
in experiment files. Never disable encryption, logging, backup, admission policy
or security monitoring. Fault-injection services, telemetry, synthetic traffic,
duplicate capacity and isolated environments incur cost; tag, budget and expire.

## Cleanup

Stop the experiment, restore the desired state through GitOps/IaC, verify three
healthy replicas, confirm the SLO and security controls, retain audit evidence,
then delete only temporary evidence copies and ephemeral lab resources.
