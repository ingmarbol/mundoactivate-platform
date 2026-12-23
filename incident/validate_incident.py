#!/usr/bin/env python3
import json
import re
import sys

import yaml


def fail(message):
    print(f"FAIL {message}")
    raise SystemExit(1)


if len(sys.argv) != 4:
    fail("usage: validate_incident.py INCIDENT POLICY EVIDENCE")

incident = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))["incident"]
policy = yaml.safe_load(open(sys.argv[2], encoding="utf-8"))["policy"]
evidence = json.load(open(sys.argv[3], encoding="utf-8"))

required = ["id", "service", "owner", "severity", "environment", "clouds", "trigger", "user_impact", "roles", "objectives", "communication", "automation", "evidence", "closure"]
if any(not incident.get(key) for key in required):
    fail("incident contract is incomplete")
if set(incident["clouds"]) != {"aws", "azure"}:
    fail("multicloud scope is incomplete")
if not re.fullmatch(r"INC-[A-Z]+-[0-9]{4}", incident["id"]):
    fail("incident id is invalid")
if incident["severity"] not in {"SEV1", "SEV2", "SEV3", "SEV4"}:
    fail("severity is invalid")
print("PASS incident identity, impact, severity and multicloud scope")

required_controls = [key for key in policy if key.endswith("_required")]
if not required_controls or not all(policy[key] is True for key in required_controls):
    fail("mandatory incident controls are incomplete")
if policy["security_controls_must_remain_enabled"] is not True or policy["destructive_actions_forbidden"] is not True:
    fail("security or destructive-action guardrail is missing")
if not all(value == "assigned" for value in incident["roles"].values()):
    fail("incident roles are incomplete")
if incident["communication"]["internal_update_minutes"] > policy["maximum_internal_update_minutes"]:
    fail("communication cadence exceeds policy")
print("PASS command roles, communications, security and closure controls")

automation = incident["automation"]
if automation["action"] not in policy["allowed_automation_actions"]:
    fail("automation action is not allowed")
if automation["approval_required"] is not True:
    fail("write automation requires approval")
if automation["max_attempts"] > policy["maximum_automation_attempts"]:
    fail("automation attempts exceed policy")
if not re.fullmatch(r"sha256:[0-9a-f]{64}", automation["rollback_revision"]):
    fail("rollback revision is not immutable")
print("PASS guarded automation, approval, attempt limit and immutable rollback")

if evidence["incident_id"] != incident["id"]:
    fail("evidence incident id does not match")
if evidence["acknowledged_minutes"] > min(incident["objectives"]["mtta_minutes_max"], policy["maximum_mtta_minutes"]):
    fail("MTTA objective breached")
if evidence["mitigated_minutes"] > min(incident["objectives"]["mitigation_minutes_max"], policy["maximum_mitigation_minutes"]):
    fail("mitigation objective breached")
if evidence["recovered_minutes"] > min(incident["objectives"]["recovery_minutes_max"], policy["maximum_recovery_minutes"]):
    fail("recovery objective breached")
required_evidence = ["roles_assigned", "communication_updates_sent", "automation_approved", "rollback_verified", "slo_recovered", "security_controls_enabled", "metrics_traces_logs_retained", "timeline_retained", "postmortem_created", "cleanup_verified"]
if not all(evidence[key] is True for key in required_evidence):
    fail("incident evidence is incomplete")
if evidence["automation_attempts"] > automation["max_attempts"]:
    fail("automation exceeded the approved attempt limit")
print("PASS MTTA, mitigation, recovery, communications and evidence")
print("RESULT: MULTICLOUD INCIDENT RESPONSE GATE APPROVED")
