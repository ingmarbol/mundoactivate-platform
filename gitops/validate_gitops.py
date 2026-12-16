#!/usr/bin/env python3
import json, re, sys, yaml

def fail(message):
    print(f"FAIL {message}")
    raise SystemExit(1)

if len(sys.argv) != 4:
    fail("usage: validate_gitops.py APPLICATION POLICY ANALYSIS")
app = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))["application"]
policy = yaml.safe_load(open(sys.argv[2], encoding="utf-8"))["policy"]
analysis = json.load(open(sys.argv[3], encoding="utf-8"))

required_app = ["name", "owner", "repository", "path", "target_revision", "destination_namespace", "clusters", "sync", "security", "promotion"]
if any(not app.get(k) for k in required_app):
    fail("application metadata is incomplete")
if set(app["clusters"]) != {"eks-prod", "aks-prod"}:
    fail("multicloud cluster targets are incomplete")
sync = app["sync"]
if not all(sync.get(k) is True for k in ["automated", "self_heal", "prune"]) or sync.get("allow_empty") is not False:
    fail("safe reconciliation controls are incomplete")
print("PASS multicloud application and safe reconciliation controls")

required_controls = [k for k in policy if k.endswith("_required")]
if not required_controls or not all(policy[k] is True for k in required_controls):
    fail("required GitOps policy controls are incomplete")
if any(policy.get(k) is not True for k in ["git_is_source_of_truth", "allow_empty_forbidden", "cluster_admin_for_workload_forbidden"]):
    fail("source-of-truth or privilege policy is invalid")
print("PASS Git, review, signature, admission, secrets and least-privilege policies")

if analysis["sync_status"] != "Synced" or analysis["health_status"] != "Healthy" or analysis["drift_detected"] is not False:
    fail("application is not synchronized, healthy and drift-free")
if not re.fullmatch(r"sha256:[0-9a-f]{64}", analysis["revision"]):
    fail("deployed revision is not an immutable digest")
if not analysis["signature_verified"] or analysis["policy_checks"] != "pass" or analysis["secret_scan"] != "pass" or analysis["image_scan"] != "pass":
    fail("security verification failed")
print("PASS sync, health, immutable revision and security verification")

if analysis["canary_steps_percent"] != policy["allowed_canary_steps_percent"]:
    fail("canary steps do not match policy")
m = analysis["metrics"]
if m["error_rate_percent"] > policy["maximum_error_rate_percent"]:
    fail(f"error rate {m['error_rate_percent']} exceeds policy")
if m["p95_latency_ms"] > policy["maximum_p95_latency_ms"]:
    fail(f"p95 latency {m['p95_latency_ms']} exceeds policy")
if m["success_rate_percent"] < policy["minimum_success_rate_percent"]:
    fail(f"success rate {m['success_rate_percent']} is below policy")
if not all(analysis[k] is True for k in ["rollback_tested", "production_approved", "cleanup_verified"]):
    fail("rollback, approval or cleanup evidence is missing")
print("PASS canary metrics, production approval, rollback and cleanup evidence")
print("RESULT: MULTICLOUD GITOPS PROMOTION APPROVED")
