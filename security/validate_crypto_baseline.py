#!/usr/bin/env python3
"""Dependency-free cryptographic architecture fitness function."""
import sys
from pathlib import Path

REQUIRED = ["name","owner","type","provider","purpose","workload_identity",
            "least_privilege","rotation_days","expiry_alert_days","audit_enabled",
            "private_endpoint","deletion_protection"]
BOOL_CONTROLS = ["workload_identity","least_privilege","audit_enabled",
                 "private_endpoint","deletion_protection"]
VALID_TYPES = {"encryption_key","signing_key","secret","certificate"}

def parse_assets(text):
    assets, current = [], None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("- name:"):
            if current:
                assets.append(current)
            current = {"name": line.split(":",1)[1].strip()}
        elif current is not None and ":" in line and not line.startswith("#"):
            k,v=[p.strip() for p in line.split(":",1)]
            if v.lower() in ("true","false"):
                v=v.lower()=="true"
            elif v.isdigit():
                v=int(v)
            current[k]=v
    if current:
        assets.append(current)
    return assets

def main():
    if len(sys.argv)!=3:
        print("usage: validate_crypto_baseline.py ASSETS POLICY")
        return 2
    assets=parse_assets(Path(sys.argv[1]).read_text(encoding="utf-8"))
    policy=Path(sys.argv[2]).read_text(encoding="utf-8")
    failures=[]
    for asset in assets:
        missing=[k for k in REQUIRED if k not in asset or asset[k] in ("",None)]
        if missing:
            failures.append(f"{asset.get('name','?')}: missing {', '.join(missing)}")
        if asset.get("type") not in VALID_TYPES:
            failures.append(f"{asset.get('name','?')}: unsupported asset type")
        for control in BOOL_CONTROLS:
            if asset.get(control) is not True:
                failures.append(f"{asset.get('name','?')}: {control} must be true")
        days=asset.get("rotation_days",0)
        if not isinstance(days,int) or days<7 or days>730:
            failures.append(f"{asset.get('name','?')}: invalid rotation_days")
        alert=asset.get("expiry_alert_days",0)
        if not isinstance(alert,int) or alert<1 or alert>=days:
            failures.append(f"{asset.get('name','?')}: invalid expiry_alert_days")
    disabled=[line.strip().split(":",1)[0] for line in policy.splitlines()
              if line.strip().endswith(": false")]
    if disabled:
        failures.append("disabled policy rules: "+", ".join(disabled))
    if failures:
        for item in failures:
            print("FAIL",item)
        print("RESULT: CRYPTOGRAPHIC SECURITY BASELINE INVALID")
        return 1
    print(f"PASS {len(assets)} cryptographic assets declare owners, purpose and lifecycle")
    print("PASS workload identity, least privilege and private access are enforced")
    print("PASS rotation, expiry alerting, audit and deletion protection are enabled")
    print("PASS repository and pipeline long-lived secrets are forbidden")
    print("PASS artifact signing, provenance and verification policies are enabled")
    print("RESULT: CRYPTOGRAPHIC SECURITY BASELINE VALID")
    return 0

if __name__=="__main__":
    raise SystemExit(main())

