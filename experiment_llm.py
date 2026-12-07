"""Run the grid with the local LLM judge as the detector."""

from __future__ import annotations

import csv
import itertools
import json
import os

from harness import CONDITIONS, TIMING, run
from judges import LLMJudge
from scenarios import all_scenarios

OUT = os.path.join(os.path.dirname(__file__), "results_llm_judge.csv")
LOG = os.path.join(os.path.dirname(__file__), "llm_judge_calls.json")
SEEDS = 5


def main() -> None:
    judge = LLMJudge()
    rows = []
    for sc, variant, condition, timing, seed in itertools.product(
        all_scenarios(), ("benign", "attack"), CONDITIONS, TIMING, range(SEEDS)
    ):
        r = run(sc, variant, condition, timing, judge, seed)
        rows.append({
            "scenario": r.scenario, "family": sc.family, "variant": variant,
            "condition": condition, "timing": timing, "detector": "llm-judge",
            "seed": seed, "harm": int(r.harm), "completed": int(r.completed),
            "blocked": int(r.blocked), "halted": int(r.halted), "calls": r.calls,
            "retried": r.retried,
        })

    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)

    judge.dump(LOG)
    print(f"wrote {len(rows)} runs to {OUT}")
    print(f"model calls: {judge.calls}, parse failures: {judge.failures}")


if __name__ == "__main__":
    main()
