#!/usr/bin/env python3
import json, re, sys, yaml

def fail(message):
    print(f"FAIL {message}")
    raise SystemExit(1)

if len(sys.argv) != 4:
    fail("usage: validate_sre.py SERVICE POLICY MEASUREMENT")
service = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))["service"]
policy = yaml.safe_load(open(sys.argv[2], encoding="utf-8"))["policy"]
m = json.load(open(sys.argv[3], encoding="utf-8"))

required = ["name", "owner", "product", "tier", "environments", "slo_window_days", "availability_target_percent", "latency_target_percent", "latency_threshold_ms", "traffic_unit", "runbook", "rollback_revision", "on_call_team"]
if any(not service.get(k) for k in required):
    fail("service SLO definition is incomplete")
if set(service["environments"]) != {"aws-eks-prod", "azure-aks-prod"}:
    fail("multicloud environments are incomplete")
if not re.fullmatch(r"sha256:[0-9a-f]{64}", service["rollback_revision"]):
    fail("rollback revision is not immutable")
print("PASS service ownership, SLOs, runbook and immutable rollback revision")

required_controls = [k for k in policy if k.endswith("_required")]
if not required_controls or not all(policy[k] is True for k in required_controls):
    fail("mandatory SRE controls are incomplete")
if policy["security_controls_must_remain_enabled"] is not True:
    fail("security guardrail is missing")
print("PASS error-budget, burn-rate, incident, chaos, security and cost controls")

if m["availability_percent"] < service["availability_target_percent"]:
    fail("availability SLO is not met")
if m["latency_compliance_percent"] < service["latency_target_percent"] or m["p95_latency_ms"] > service["latency_threshold_ms"]:
    fail("latency SLO is not met")
if m["remaining_error_budget_percent"] < policy["minimum_remaining_error_budget_percent"]:
    fail("remaining error budget is below policy")
print("PASS availability, latency and remaining error budget")

if m["burn_rate_1h"] > policy["maximum_fast_burn_rate"] and m["burn_rate_5m"] > policy["maximum_fast_burn_rate"]:
    fail("fast multiwindow burn-rate page threshold exceeded")
if m["burn_rate_6h"] > policy["maximum_slow_burn_rate"] and m["burn_rate_30m"] > policy["maximum_slow_burn_rate"]:
    fail("slow multiwindow burn-rate page threshold exceeded")
if m["mttr_minutes"] > policy["maximum_mttr_minutes"] or m["canary_percent"] != policy["required_canary_percent"]:
    fail("MTTR or canary guardrail violates policy")
if not all(m[k] is True for k in ["runbook_verified", "rollback_tested", "security_controls_enabled", "incident_evidence_retained", "cleanup_verified"]):
    fail("operational evidence is incomplete")
print("PASS burn-rate windows, MTTR, canary, rollback and operational evidence")
print("RESULT: MULTICLOUD SRE RELEASE GATE APPROVED")
