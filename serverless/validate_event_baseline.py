#!/usr/bin/env python3
import json, sys, yaml

def fail(message):
    print(f"FAIL {message}")
    raise SystemExit(1)

if len(sys.argv) != 4:
    fail("usage: validate_event_baseline.py COMPONENTS POLICY EVENTS")

components = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))["components"]
cfg = yaml.safe_load(open(sys.argv[2], encoding="utf-8"))["policy"]
events = [json.loads(line) for line in open(sys.argv[3], encoding="utf-8") if line.strip()]

required = {"id", "provider", "type", "owner", "identity_model", "private_delivery", "encryption_at_rest", "observability"}
if not components or any(required - set(c) for c in components):
    fail("component catalog is incomplete")
if any(c["provider"] not in {"aws", "azure"} or not c["owner"] for c in components):
    fail("provider or owner is invalid")
if any(c["private_delivery"] is not True or c["encryption_at_rest"] is not True or c["observability"] is not True for c in components):
    fail("delivery, encryption and observability baseline is incomplete")
print(f"PASS {len(components)} components declare ownership, identity, private delivery, encryption and observability")

security = ["schema_validation", "source_and_subject_validation", "least_privilege", "no_static_credentials", "payload_redaction", "infrastructure_as_code", "security_scanning"]
if not all(cfg.get(k) is True for k in security):
    fail("security and supply-chain controls are incomplete")
print("PASS schema, source validation, least privilege, secretless identity and security scanning are enforced")

reliability = ["idempotency_required", "ordering_not_assumed", "dead_letter_required", "replay_requires_approval", "poison_event_quarantine"]
if not all(cfg.get(k) is True for k in reliability):
    fail("reliability and replay controls are incomplete")
if not (1 <= cfg.get("max_retry_attempts", 0) <= 30) or not (1 <= cfg.get("event_ttl_minutes", 0) <= 1440):
    fail("retry attempts or event TTL are outside policy")
print("PASS idempotency, retry, TTL, DLQ, quarantine and approval-gated replay are enforced")

operations = ["trace_context_required", "structured_logging", "reserved_concurrency_defined", "budget_alarm_defined", "evidence_retention"]
if not all(cfg.get(k) is True for k in operations):
    fail("operations, cost or evidence controls are incomplete")
print("PASS trace context, structured logs, concurrency, budget and evidence controls are enforced")

required_event = {"id", "type", "source", "subject", "trace_id", "valid", "poison"}
if any(required_event - set(e) for e in events):
    fail("test event schema is incomplete")
seen, processed, duplicates, dlq = set(), [], [], []
for event in events:
    if not event["valid"] or event["poison"]:
        dlq.append(event["id"]); continue
    if event["id"] in seen:
        duplicates.append(event["id"]); continue
    seen.add(event["id"]); processed.append(event["id"])
if processed != ["evt-course-001"] or duplicates != ["evt-course-001"] or dlq != ["evt-course-002"]:
    fail("event simulation produced an unexpected result")
print("PASS simulation processed one event, suppressed one duplicate and quarantined one poison event")
print("RESULT: SERVERLESS EVENT-DRIVEN BASELINE VALID")
