# Session 42 — CSPM, CNAPP y Exposure Management multicloud

## Objective

Operate a contextual security-posture baseline that correlates inventory,
internet exposure, effective permissions, vulnerabilities, sensitive data and
runtime signals across AWS, Azure, EKS, AKS and the software supply chain.

## Test

```bash
python3 posture/validate_posture_baseline.py \
  posture/asset-inventory.yaml posture/posture-policy.yaml
```

Expected result: `RESULT: MULTICLOUD POSTURE BASELINE VALID`.

## Negative test

On a temporary copy set `severity_sla_hours.critical` to `48`. Validation must
fail because critical exposures exceed the 24-hour remediation SLA.

## Evidence

- Positive and negative validator output.
- One sanitized AWS exposure/attack-path finding and one Azure attack path.
- Triage record with asset owner, business criticality and remediation SLA.
- Pull request or change record that breaks an attack path.
- Before/after evidence and time-to-remediate measurement.

## Security and cost

No credentials or sensitive identifiers are included. Estimate CSPM/CNAPP
plans, agentless scanning, log ingestion, retention and cross-region transfer.
Automatic remediation remains approval-gated and uses least privilege.

## Cleanup

Delete only temporary negative-test copies and ephemeral lab findings. Preserve
the baseline, decisions, exceptions and before/after evidence as audit records.
