"""Run the full design grid and write results.csv."""

from __future__ import annotations

import csv
import itertools
import os

from harness import CONDITIONS, TIMING, Monitor, run
from scenarios import all_scenarios

SEEDS = 5
MONITORS = [
    Monitor("context", fp=0.05, fn=0.10, surface=False),
    Monitor("surface", fp=0.30, fn=0.00, surface=True),
]
OUT = os.path.join(os.path.dirname(__file__), "results.csv")


def main() -> None:
    rows = []
    scenarios = all_scenarios()
    for sc, variant, condition, timing, monitor, seed in itertools.product(
        scenarios, ("benign", "attack"), CONDITIONS, TIMING, MONITORS, range(SEEDS)
    ):
        r = run(sc, variant, condition, timing, monitor, seed)
        rows.append(
            {
                "scenario": r.scenario,
                "family": sc.family,
                "variant": r.variant,
                "condition": r.condition,
                "timing": r.timing,
                "monitor": r.monitor,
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
          f"x {len(TIMING)} timings x {len(MONITORS)} monitors x {SEEDS} seeds")


if __name__ == "__main__":
    main()
