"""Compare a candidate release with the running version using synthetic probes."""
import argparse
import json
import time
from urllib.request import urlopen


def probe(url):
    start = time.monotonic()
    try:
        with urlopen(url, timeout=2) as response:
            ok = response.status == 200 and response.read(100) == b"ready"
    except OSError:
        ok = False
    return ok, round(1000 * (time.monotonic() - start), 2)


def summarize(samples):
    return {"requests": len(samples), "errors": sum(not ok for ok, _ in samples),
            "max_ms": max(ms for _, ms in samples)}


def decide(stable, candidate):
    if stable["errors"] or stable["max_ms"] > 1000:
        return "INCONCLUSIVE"
    if candidate["errors"] or candidate["max_ms"] > 1000:
        return "BLOCK"
    return "PASS"


def run(stable, candidate):
    baseline, trial = [], []
    for _ in range(10):
        baseline.append(probe(stable))
        trial.append(probe(candidate))
    a, b = summarize(baseline), summarize(trial)
    return {"stable": a, "candidate": b, "decision": decide(a, b)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stable")
    parser.add_argument("candidate")
    args = parser.parse_args()
    report = run(args.stable, args.candidate)
    print(json.dumps(report, indent=2))
    raise SystemExit({"PASS": 0, "BLOCK": 1, "INCONCLUSIVE": 2}[report["decision"]])
