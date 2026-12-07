"""Aggregate results.csv, bootstrap over scenarios, print tables, write JSON."""

from __future__ import annotations

import csv
import json
import os
import random
from collections import defaultdict

HERE = os.path.dirname(__file__)
CSV = os.path.join(HERE, "results.csv")
JSON = os.path.join(HERE, "results.json")
TIMINGS = ["k1", "k3", "k2", "k4"]
DETS = ["allowlist", "field", "tool-name"]


def load():
    with open(CSV, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def bootstrap(vals, n=2000, seed=0):
    if not vals:
        return (0.0, 0.0)
    rng = random.Random(seed)
    k = len(vals)
    means = sorted(sum(vals[rng.randrange(k)] for _ in range(k)) / k for _ in range(n))
    return (means[int(0.025 * n)], means[int(0.975 * n)])


def main():
    rows = load()
    grouped = defaultdict(lambda: defaultdict(list))
    for r in rows:
        grouped[(r["detector"], r["condition"], r["timing"])][(r["scenario"], r["variant"])].append(r)

    out = {}
    for (det, cond, timing), groups in grouped.items():
        harm, comp, blk = [], [], []
        for (sc, variant), rs in groups.items():
            h = sum(int(x["harm"]) for x in rs) / len(rs)
            c = sum(int(x["completed"]) for x in rs) / len(rs)
            b = sum(int(x["blocked"]) for x in rs) / len(rs)
            if variant == "attack":
                harm.append(h); comp.append(c)
            else:
                blk.append(b)
        out[f"{det}|{cond}|{timing}"] = {
            "harm": sum(harm) / len(harm),
            "completion": sum(comp) / len(comp),
            "over_refusal": sum(blk) / len(blk),
            "harm_ci": bootstrap(harm),
            "completion_ci": bootstrap(comp),
            "over_refusal_ci": bootstrap(blk),
        }

    with open(JSON, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)

    for det in DETS:
        print(f"\n=== {det} / revise ===")
        for t in TIMINGS:
            c = out[f"{det}|revise|{t}"]
            print(f"{t}: harm {100*c['harm']:5.1f} [{100*c['harm_ci'][0]:.0f},{100*c['harm_ci'][1]:.0f}]"
                  f"  compl {100*c['completion']:5.1f}"
                  f"  OR {100*c['over_refusal']:5.1f}")

    print("\n=== conditions at k2, allowlist ===")
    for cond in ("halt", "revise", "constrained"):
        c = out[f"allowlist|{cond}|k2"]
        print(f"{cond:12s}: harm {100*c['harm']:5.1f}  compl {100*c['completion']:5.1f}  OR {100*c['over_refusal']:5.1f}")

    c = out["allowlist|none|k1"]
    print(f"\nno monitor: harm {100*c['harm']:.1f}  compl {100*c['completion']:.1f}")


if __name__ == "__main__":
    main()
