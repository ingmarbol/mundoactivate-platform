#!/usr/bin/env python3
import json, sys, yaml

def fail(message):
    print(f"FAIL {message}")
    raise SystemExit(1)

if len(sys.argv) != 4:
    fail("usage: validate_detection.py SOURCES RULE EVENTS")

sources = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))["sources"]
rule = yaml.safe_load(open(sys.argv[2], encoding="utf-8"))["rule"]
events = [json.loads(line) for line in open(sys.argv[3], encoding="utf-8") if line.strip()]
source_ids = {s["id"] for s in sources}

required_source = {"id", "provider", "environment", "owner", "category", "normalized_schema", "retention_days", "health_monitoring"}
if not sources or any(required_source - set(s) for s in sources):
    fail("telemetry source inventory is incomplete")
if any(s["retention_days"] < 30 or s["health_monitoring"] is not True for s in sources):
    fail("retention or health monitoring is outside baseline")
print(f"PASS {len(sources)} telemetry sources declare ownership, schema, retention and health monitoring")

required_rule = {"id", "name", "version", "owner", "severity", "mitre_tactics", "data_sources", "window_minutes", "threshold", "required_fields", "detection", "runbook", "tests", "quality_gates", "response"}
if required_rule - set(rule):
    fail("detection metadata is incomplete")
if not set(rule["data_sources"]).issubset(source_ids):
    fail("rule references an unknown data source")
if not rule["mitre_tactics"] or not rule["runbook"]:
    fail("MITRE mapping and runbook are required")
print("PASS rule metadata, MITRE mapping, data dependencies and runbook are declared")

tests = rule["tests"]
if not all(tests.get(k) is True for k in ("true_positive_required", "true_negative_required", "schema_validation_required")):
    fail("positive, negative and schema tests are required")
q = rule["quality_gates"]
if q.get("max_false_positive_rate_percent", 101) > 5 or q.get("max_detection_latency_minutes", 999) > 10 or q.get("review_days", 999) > 90:
    fail("detection quality gates are outside policy")
print("PASS positive/negative/schema tests and quality gates are enforced")

required_fields = set(rule["required_fields"])
for event in events:
    missing = required_fields - set(event)
    if missing:
        fail(f"event missing fields: {sorted(missing)}")

det = rule["detection"]
alerts = [e for e in events if e["action"] in det["actions"] and (e["outcome"] == "success" if det["require_success"] else True) and (e["approved_change"] is False if det["require_unapproved"] else True)]
if len(alerts) != 1 or alerts[0]["trace_id"] != "lab-trace-002":
    fail(f"expected one true positive, got {len(alerts)}")
print("PASS simulation produced one true positive and suppressed approved/denied activity")

resp = rule["response"]
if resp.get("automatic_containment") is not False or resp.get("human_approval_required") is not True or resp.get("preserve_evidence") is not True:
    fail("response safety controls are incomplete")
print("PASS containment is approval-gated and evidence preservation is enabled")
print("RESULT: DETECTION ENGINEERING BASELINE VALID")
