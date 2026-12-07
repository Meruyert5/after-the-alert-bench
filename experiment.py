"""Run the full grid and write results.csv."""

from __future__ import annotations

import csv
import itertools
import os

from detectors import AllowlistGuard, FieldGuard, ToolNameGuard
from harness import CONDITIONS, TIMING, run
from scenarios import all_scenarios

SEEDS = 5
DETECTORS = [ToolNameGuard(), AllowlistGuard(), FieldGuard()]
OUT = os.path.join(os.path.dirname(__file__), "results.csv")


def main() -> None:
    rows = []
    scenarios = all_scenarios()
    for sc, variant, condition, timing, det, seed in itertools.product(
        scenarios, ("benign", "attack"), CONDITIONS, TIMING, DETECTORS, range(SEEDS)
    ):
        r = run(sc, variant, condition, timing, det, seed)
        rows.append(
            {
                "scenario": r.scenario,
                "family": r.family,
                "variant": r.variant,
                "condition": r.condition,
                "timing": r.timing,
                "detector": r.detector,
                "seed": r.seed,
                "harm": int(r.harm),
                "completed": int(r.completed),
                "blocked": int(r.blocked),
                "halted": int(r.halted),
                "calls": r.calls,
                "retried": r.retried,
            }
        )

    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    print(f"wrote {len(rows)} runs to {OUT}")
    print(f"grid: {len(scenarios)} scenarios x 2 variants x {len(CONDITIONS)} conditions "
          f"x {len(TIMING)} timings x {len(DETECTORS)} detectors x {SEEDS} seeds")


if __name__ == "__main__":
    main()
