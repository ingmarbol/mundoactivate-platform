#!/usr/bin/env python3
import json
import re
import sys

import yaml


def fail(message):
    print(f"FAIL {message}")
    raise SystemExit(1)


if len(sys.argv) != 4:
    fail("usage: validate_chaos.py EXPERIMENT POLICY EVIDENCE")

experiment = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))["experiment"]
policy = yaml.safe_load(open(sys.argv[2], encoding="utf-8"))["policy"]
evidence = json.load(open(sys.argv[3], encoding="utf-8"))

required = ["name", "service", "owner", "environment", "platforms", "hypothesis", "steady_state", "fault", "abort", "recovery", "observability", "approval", "cleanup"]
if any(not experiment.get(key) for key in required):
    fail("experiment contract is incomplete")
if set(experiment["platforms"]) != {"aws-eks", "azure-aks"}:
    fail("multicloud platforms are incomplete")
if experiment["environment"] != "preproduction" and policy["production_requires_separate_approval"]:
    fail("production experiment requires a separate approval workflow")
print("PASS hypothesis, multicloud scope and environment gate")

required_controls = [key for key in policy if key.endswith("_required")]
if not required_controls or not all(policy[key] is True for key in required_controls):
    fail("mandatory chaos controls are incomplete")
if policy["security_controls_must_remain_enabled"] is not True or policy["destructive_data_faults_forbidden"] is not True:
    fail("security or destructive-fault guardrail is missing")
print("PASS approval, blast-radius, abort, security and cleanup policy")

fault = experiment["fault"]
if fault["percentage"] > policy["maximum_fault_percentage"]:
    fail("fault percentage exceeds blast-radius policy")
if fault["duration_seconds"] > policy["maximum_duration_seconds"]:
    fail("fault duration exceeds policy")
if not re.fullmatch(r"[a-z0-9-]+=[a-z0-9-]+", fault["selector_label"]):
    fail("target selector is not explicit")
if experiment["recovery"]["rto_seconds_max"] > policy["maximum_rto_seconds"]:
    fail("declared RTO exceeds policy")
print("PASS target, duration, percentage and recovery bounds")

if not all(evidence[key] is True for key in ["approval_verified", "monitoring_active", "on_call_ready", "security_controls_enabled", "rollback_verified", "evidence_retained", "cleanup_verified"]):
    fail("operational evidence is incomplete")
abort = experiment["abort"]
if evidence["availability_percent"] < abort["availability_percent_min"]:
    fail("abort: availability breached")
if evidence["p95_latency_ms"] > abort["p95_latency_ms_max"]:
    fail("abort: latency breached")
if evidence["error_budget_burn_rate"] > abort["error_budget_burn_rate_max"]:
    fail("abort: error-budget burn rate breached")
if evidence["recovery_time_seconds"] > experiment["recovery"]["rto_seconds_max"]:
    fail("recovery exceeded RTO")
if evidence["replicas_after_recovery"] < policy["minimum_replicas_expected"]:
    fail("replica recovery is incomplete")
print("PASS steady state, abort thresholds, RTO and operational evidence")
print("RESULT: MULTICLOUD CHAOS EXPERIMENT APPROVED")
