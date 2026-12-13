#!/usr/bin/env python3
import json, re, sys, yaml

def fail(message):
    print(f"FAIL {message}")
    raise SystemExit(1)

if len(sys.argv) != 4:
    fail("usage: validate_mlops.py MODEL_CARD POLICY EVALUATION")

card = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))["model"]
policy = yaml.safe_load(open(sys.argv[2], encoding="utf-8"))["policy"]
evaluation = json.load(open(sys.argv[3], encoding="utf-8"))

required_card = ["name", "version", "owner", "product", "artifact_digest", "dataset_version", "code_revision", "training_run", "intended_use", "prohibited_use", "approval_status", "rollback_version"]
if any(not card.get(k) for k in required_card):
    fail("model card or lineage is incomplete")
if card["approval_status"] != "approved":
    fail("model is not approved for promotion")
if not re.fullmatch(r"sha256:[0-9a-f]{64}", card["artifact_digest"]):
    fail("artifact digest is not immutable SHA-256")
print("PASS model card, approval, lineage and immutable artifact digest")

required_controls = [k for k, v in policy.items() if k.endswith("_required")]
if not required_controls or not all(policy[k] is True for k in required_controls):
    fail("mandatory MLOps security controls are incomplete")
if policy.get("public_endpoint_forbidden") is not True or policy.get("pii_in_prompts_or_logs_forbidden") is not True:
    fail("network or data-protection guardrail is missing")
print("PASS identity, network, supply-chain, monitoring and human-review guardrails")

metrics = {
    "accuracy": (evaluation["accuracy"], policy["minimum_accuracy"], ">="),
    "recall": (evaluation["recall"], policy["minimum_recall"], ">="),
    "demographic_parity_difference": (evaluation["demographic_parity_difference"], policy["maximum_demographic_parity_difference"], "<="),
    "data_drift_score": (evaluation["data_drift_score"], policy["maximum_data_drift_score"], "<="),
    "p95_latency_ms": (evaluation["p95_latency_ms"], policy["maximum_p95_latency_ms"], "<=")
}
for name, (actual, threshold, operator) in metrics.items():
    ok = actual >= threshold if operator == ">=" else actual <= threshold
    if not ok:
        fail(f"{name}={actual} violates threshold {operator}{threshold}")
    print(f"PASS {name}={actual} threshold {operator}{threshold}")

checks = evaluation["security_checks"]
if any(checks[k] != "pass" for k in ["secret_scan", "image_scan", "dependency_scan"]) or checks["signature_verified"] is not True:
    fail("software supply-chain checks failed")
deployment = evaluation["deployment"]
if deployment["identity_mode"] != "managed" or deployment["network_mode"] != "private" or not all(deployment[k] is True for k in ["encryption", "prediction_log_redaction", "rollback_tested", "high_impact_human_review"]):
    fail("deployment security or rollback controls failed")
print("PASS supply-chain and production deployment controls")
print("RESULT: SECURE MULTICLOUD MLOPS PROMOTION APPROVED")
