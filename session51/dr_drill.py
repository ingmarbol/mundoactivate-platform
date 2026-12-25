"""Offline rehearsal: never contacts AWS, Azure, DNS or Kubernetes."""
import argparse
import json


def rehearse(lag, fenced, ready, dns_delay):
    """Return the decisions and the simulated user-visible recovery time."""
    events = ["t=0: incident declared", "t=60: assess replica and writer"]
    if not fenced:
        return events + ["HOLD: old writer not fenced"], None
    if lag > 300:
        return events + ["HOLD: estimated RPO exceeds 300 s"], None
    if not ready:
        return events + ["HOLD: standby capacity/dependencies not ready"], None
    events += [
        "t=120: promote standby; verify exactly one writer",
        "t=150: verify test transaction; authorize routing",
    ]
    # Model connection/cache delay; do not equate TTL with convergence.
    recovery = 150 + dns_delay + 60
    events.append(f"t={recovery}: synthetic journey stability verified")
    if recovery > 900:
        events.append("REVIEW: RTO exceeds 900 s")
    return events, recovery


def seconds(value):
    number = int(value)
    if number < 0:
        raise argparse.ArgumentTypeError("seconds must be nonnegative")
    return number


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--lag", type=seconds, default=45)
    args.add_argument("--dns-delay", type=seconds, default=90)
    args.add_argument("--writer-unfenced", action="store_true")
    args.add_argument("--standby-not-ready", action="store_true")
    opts = args.parse_args()
    events, rto = rehearse(
        opts.lag, not opts.writer_unfenced,
        not opts.standby_not_ready, opts.dns_delay,
    )
    print(json.dumps({"events": events, "rto_s": rto}, indent=2))
    return 2 if rto is None else int(rto > 900)


if __name__ == "__main__":
    raise SystemExit(main())
