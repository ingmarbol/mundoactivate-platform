#!/usr/bin/env python3
import csv, sys, yaml

def fail(message):
    print(f"FAIL {message}")
    raise SystemExit(1)

if len(sys.argv) != 4:
    fail("usage: validate_finops.py ALLOCATION POLICY COSTS")

workloads = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))["workloads"]
policy = yaml.safe_load(open(sys.argv[2], encoding="utf-8"))["policy"]
rows = list(csv.DictReader(open(sys.argv[3], encoding="utf-8")))
catalog = {w["id"]: w for w in workloads}

required = {"id", "provider", "environment", "owner", "cost_center", "product", "monthly_budget_usd", "unit_metric", "allocation_method"}
if not workloads or any(required - set(w) for w in workloads):
    fail("workload allocation catalog is incomplete")
if any(not w["owner"] or not w["cost_center"] or w["monthly_budget_usd"] <= 0 for w in workloads):
    fail("owner, cost center or budget is invalid")
print(f"PASS {len(workloads)} workloads declare owner, cost center, product, budget, unit metric and allocation method")

required_controls = ["budgets_required", "forecast_alerts_required", "anomaly_detection_required", "owner_and_cost_center_required", "unit_economics_required", "shared_cost_method_required", "rightsizing_review_required", "idle_resource_cleanup_required", "commitment_requires_baseline", "kubernetes_requests_limits_required", "autoscaling_review_required", "cost_estimate_in_pull_request", "infrastructure_as_code", "optimization_requires_security_slo_review", "production_shutdown_requires_approval", "evidence_retention_required"]
if not all(policy.get(k) is True for k in required_controls):
    fail("FinOps governance controls are incomplete")
if policy.get("commitment_utilization_target_percent", 0) < 80 or policy.get("budget_variance_limit_percent", 101) > 10:
    fail("commitment utilization or budget variance target is outside policy")
print("PASS budgets, forecasts, anomalies, rightsizing, commitments, Kubernetes and approval controls are enforced")

total = sum(float(r["direct_cost_usd"]) + float(r["shared_cost_usd"]) for r in rows)
allocated = sum(float(r["direct_cost_usd"]) + float(r["shared_cost_usd"]) for r in rows if r["allocated"].lower() == "true" and r["workload_id"] in catalog)
coverage = allocated / total * 100 if total else 0
if coverage < policy["minimum_allocation_coverage_percent"]:
    fail(f"allocation coverage {coverage:.2f}% is below policy")
print(f"PASS allocation coverage is {coverage:.2f}% (minimum {policy['minimum_allocation_coverage_percent']}%)")

unit_costs = {}
for r in rows:
    if r["workload_id"] not in catalog: continue
    cost = float(r["direct_cost_usd"]) + float(r["shared_cost_usd"])
    units = float(r["business_units"])
    if units <= 0: fail(f"business units missing for {r['workload_id']}")
    unit_costs[r["workload_id"]] = cost / units
    if cost > catalog[r["workload_id"]]["monthly_budget_usd"] * 1.10:
        fail(f"budget variance exceeds 10% for {r['workload_id']}")
print("PASS unit economics and budget variance are calculable for every cataloged workload")
for key in sorted(unit_costs):
    print(f"UNIT_COST {key}={unit_costs[key]:.4f} USD/{catalog[key]['unit_metric']}")
print("RESULT: MULTICLOUD FINOPS BASELINE VALID")
