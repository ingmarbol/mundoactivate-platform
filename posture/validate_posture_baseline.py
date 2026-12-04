#!/usr/bin/env python3
import sys, yaml

def fail(message):
    print(f"FAIL {message}")
    raise SystemExit(1)

if len(sys.argv) != 3:
    fail("usage: validate_posture_baseline.py ASSETS POLICY")

assets = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))["assets"]
cfg = yaml.safe_load(open(sys.argv[2], encoding="utf-8"))
policy, sla = cfg["policy"], cfg["severity_sla_hours"]

if not assets or any(not a.get(k) for a in assets for k in ("id", "provider", "environment", "owner", "criticality")):
    fail("asset inventory lacks required ownership and criticality context")
if any(a["provider"] not in {"aws", "azure"} for a in assets):
    fail("unsupported provider")
if any(a["criticality"] not in {"low", "medium", "high", "critical"} for a in assets):
    fail("invalid criticality")
print(f"PASS {len(assets)} assets declare provider, owner, environment and criticality")

required_context = ["internet_exposure_reviewed", "effective_permissions_analyzed", "vulnerability_context_enabled", "sensitive_data_context_enabled", "attack_path_analysis_enabled"]
if not all(policy.get(k) is True for k in required_context):
    fail("risk context and attack-path analysis must be enabled")
print("PASS exposure, permissions, vulnerability, data and attack-path context are enabled")

if not all(policy.get(k) is True for k in ("runtime_detection_enabled", "centralized_findings_enabled", "evidence_retention_enabled")):
    fail("detection, central findings and evidence retention are required")
print("PASS runtime detection, centralized findings and evidence retention are enabled")

if not all(policy.get(k) is True for k in ("ticket_sla_enabled", "exception_expiry_required", "remediation_via_pull_request", "automatic_remediation_requires_approval")):
    fail("governed remediation controls are incomplete")
if sla.get("critical", 999) > 24 or sla.get("high", 999) > 72 or not (1 <= cfg.get("exception_max_days", 0) <= 30):
    fail("critical/high SLA or exception lifetime is outside policy")
print("PASS remediation SLA, expiring exceptions, pull requests and approval gates are enforced")

if not policy.get("cost_budget_defined"):
    fail("cost budget is required")
print("PASS cost budget and operating guardrails are defined")
print("RESULT: MULTICLOUD POSTURE BASELINE VALID")
