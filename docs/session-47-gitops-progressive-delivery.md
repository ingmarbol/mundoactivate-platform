# Session 47 - GitOps multicloud with Argo CD, Flux and progressive delivery

## Objective

Validate a secure pull-based GitOps baseline for EKS and AKS with Git as source
of truth, drift detection, self-heal, signed and immutable artifacts, policy
admission, externalized secrets, canary metrics, approval and rollback.

## Test

Run: python3 gitops/validate_gitops.py gitops/application.yaml gitops/policy.yaml gitops/analysis.json

Expected: RESULT: MULTICLOUD GITOPS PROMOTION APPROVED.

## Negative test

On a temporary analysis copy set error_rate_percent to 2.4. Validation must fail
because policy permits a maximum of 1.0.

## Evidence

- Positive and negative validator output.
- Argo CD or Flux sync/health/drift state for EKS and AKS.
- Signed commit and immutable image digest verification.
- Admission-policy and secret-management evidence.
- Canary steps, metrics, production approval and rollback.
- Cleanup evidence and retained audit trail.

## Security and cost

Do not commit Kubernetes Secrets, cloud credentials, kubeconfigs, private keys,
certificates or Terraform state. GitOps controllers require least privilege and
network-restricted repository/registry access. Duplicate canary capacity and
long retention can increase cost; define budgets and teardown.

## Cleanup

Delete only temporary negative-test files and ephemeral preview/canary resources.
Preserve Git history and audit evidence. Remove cloud resources through reviewed
declarative changes and confirm no load balancers, public IPs or volumes remain.
