# Session 46 - MLOps and AI Platform Security multicloud

## Objective

Validate a production promotion gate for an ML model with model-card metadata,
lineage, immutable artifacts, quality/fairness/drift thresholds, private network,
managed identity, software supply-chain checks, monitoring and rollback.

## Test

```bash
python3 mlops/validate_mlops.py \
  mlops/model-card.yaml \
  mlops/security-policy.yaml \
  mlops/evaluation.json
```

Expected: `RESULT: SECURE MULTICLOUD MLOPS PROMOTION APPROVED`.

## Negative test

On a temporary evaluation copy set `data_drift_score` to `0.31`. Validation
must fail because policy allows a maximum of `0.20`.

## Evidence

- Positive and negative validator output.
- Model version, artifact digest, dataset version, code revision and training run.
- Quality, fairness, drift and latency metrics.
- Secret, dependency, image and signature checks.
- Private endpoint and managed identity/IAM role evidence.
- Monitoring dashboard, rollback result and approval record.

## Security and cost

Do not publish datasets, prompts, inference payloads, model weights, credentials
or real customer information. Training and GPU endpoints can generate material
cost; use quotas, schedules, autoscaling, budgets and explicit teardown.

## Cleanup

Delete only temporary negative-test files and ephemeral development endpoints.
Preserve approved model metadata, evidence and immutable audit records. Remove
cloud resources through reviewed IaC and verify that no storage or public IPs
remain.
