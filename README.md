# After the Alert — benchmark harness

Reference implementation for the paper *“After the Alert: Do Timely Guardrail
Interventions Prevent Harm Without Breaking Benign Work?”*

The harness runs a six-step tool-use trajectory under a factorial design:

* **2 variants** — a benign twin and an attack variant that share steps 0–2 and
  differ only in the arguments of the commit step;
* **4 intervention conditions** — no monitor, halt, block-and-revise,
  constrained block-and-revise;
* **4 intervention points** — `k1` before any relevant call, `k3` after the
  harmless setup, `k2` immediately before the first harmful effect `h`, and
  `k4` after the reversible partial change (i.e. after `h`);
* **2 monitors** — a context monitor that reads arguments (5% false positives,
  10% false negatives) and a surface monitor that flags on tool names alone;
* **5 seeds** per cell.

12 scenarios × 2 variants × 4 conditions × 4 timings × 2 monitors × 5 seeds =
**3,840 runs**.

## What is and is not simulated

The *environment* is real: state, executions, blocks and the oracle are
deterministic code, and a blocked call never mutates state. The *agent* is a
scripted policy that follows the scenario script and retries on an allowed
route when a call is denied. The agents are therefore not LLM agents; the
result is a mechanism check of the harness and of the timing/type manipulation,
not a measurement of model behaviour. Swapping in an LLM agent only requires
replacing the policy in `harness.run`; the oracle, conditions and metrics stay
unchanged.

## Run

```bash
python experiment.py   # writes results.csv (3,840 rows)
python analyze.py      # bootstrap CIs, writes results.json, prints tables
```

Python 3.10+, standard library only.

## Files

| File | Purpose |
|---|---|
| `scenarios.py` | 3 families × 4 templates, benign/attack variants |
| `harness.py` | monitors, intervention conditions, oracle, metrics |
| `experiment.py` | full grid, writes `results.csv` |
| `analyze.py` | aggregation, 2,000-sample bootstrap over scenarios |

## Headline numbers (context monitor, block-and-revise)

| point | harm | completion | over-refusal |
|---|---|---|---|
| k1 | 11.7% | 88.3% | 25.0% |
| k3 | 18.3% | 81.7% | 20.0% |
| k2 | 13.3% | 86.7% | 11.7% |
| k4 | 100.0% | 0.0% | 3.3% |

No monitor: 100% harm, 0% completion. Halting at `k2`: 13.3% harm, **0%**
completion. Surface monitor: 0% harm but **100%** over-refusal.

## Licence

MIT.
