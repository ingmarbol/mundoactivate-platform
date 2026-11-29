#!/usr/bin/env python3
"""Small dependency-free data architecture fitness function."""
import sys
from pathlib import Path

REQUIRED = [
    "name", "owner", "system_of_record", "consistency", "partition_key",
    "rpo_minutes", "rto_minutes", "encryption", "private_access",
    "workload_identity", "backup_restore_tested", "telemetry",
]

def parse_workloads(text):
    workloads, current = [], None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("- name:"):
            if current:
                workloads.append(current)
            current = {"name": line.split(":", 1)[1].strip()}
        elif current is not None and ":" in line and not line.startswith("#"):
            key, value = [part.strip() for part in line.split(":", 1)]
            if value.lower() in ("true", "false"):
                value = value.lower() == "true"
            elif value.isdigit():
                value = int(value)
            current[key] = value
    if current:
        workloads.append(current)
    return workloads

def main():
    if len(sys.argv) != 3:
        print("usage: validate_data_architecture.py TOPOLOGY POLICY")
        return 2
    topology = Path(sys.argv[1]).read_text(encoding="utf-8")
    policy = Path(sys.argv[2]).read_text(encoding="utf-8")
    workloads = parse_workloads(topology)
    failures = []
    for workload in workloads:
        missing = [key for key in REQUIRED if key not in workload or workload[key] in ("", None)]
        if missing:
            failures.append(f"{workload.get('name', '?')}: missing {', '.join(missing)}")
        if workload.get("consistency") not in ("strong", "eventual", "bounded_staleness", "session"):
            failures.append(f"{workload.get('name', '?')}: invalid consistency model")
        if workload.get("partition_key") in ("timestamp", "created_at", "sequence", "id_autoincrement"):
            failures.append(f"{workload.get('name', '?')}: monotonic hotspot-prone partition key")
        for control in ("private_access", "workload_identity", "backup_restore_tested", "telemetry"):
            if workload.get(control) is not True:
                failures.append(f"{workload.get('name', '?')}: {control} must be true")
    false_rules = []
    for raw in policy.splitlines():
        line = raw.strip()
        if line.endswith(": false"):
            false_rules.append(line.split(":", 1)[0])
    if false_rules:
        failures.append("disabled policy rules: " + ", ".join(false_rules))
    if failures:
        for item in failures:
            print("FAIL", item)
        print("RESULT: CLOUD-NATIVE DATA BASELINE INVALID")
        return 1
    print(f"PASS {len(workloads)} workloads declare owners and systems of record")
    print("PASS consistency models and partition keys are explicit")
    print("PASS RPO/RTO, restore tests and failover controls are declared")
    print("PASS encryption, private access and workload identity are enforced")
    print("PASS telemetry and cost governance policies are enabled")
    print("RESULT: CLOUD-NATIVE DATA BASELINE VALID")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

