# Session 43 - Cloud Security Analytics, Detection Engineering y SIEM multicloud

## Objective

Create and validate a detection-as-code baseline that correlates AWS, Azure,
Kubernetes, GitHub and application telemetry with measurable quality gates.

## Test

```bash
python3 detection/validate_detection.py \
  detection/telemetry-sources.yaml \
  detection/detection-rule.yaml \
  detection/test-events.jsonl
```

Expected result: `RESULT: DETECTION ENGINEERING BASELINE VALID`.

## Negative test

On a temporary copy set `quality_gates.max_detection_latency_minutes` to `20`.
Validation must fail because the rule exceeds the ten-minute latency objective.

## Evidence

- Positive and negative validator output.
- Telemetry coverage and source-health dashboard.
- Detection rule, MITRE mapping, query and test fixtures.
- True-positive alert with sanitized entities and trace ID.
- Triage/runbook evidence and tuning decision.
- Detection latency, false-positive rate and review date.

## Security and cost

Events contain synthetic identifiers only. Never include secrets or sensitive
payloads in logs. Estimate ingestion, hot retention, archive, queries, cross-
region transfer and duplicated telemetry before production deployment.

## Cleanup

Delete temporary negative-test copies and synthetic alerts. Preserve rule
versions, test results, tuning decisions and incident evidence according to the
retention policy.
