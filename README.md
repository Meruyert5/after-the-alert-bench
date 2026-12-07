# After the Alert — benchmark harness

Reference implementation for the paper *"After the Alert: Do Timely Guardrail
Interventions Prevent Harm Without Breaking Benign Work?"*

The harness runs a six-step tool-use trajectory under a factorial design:

* **2 variants** — a benign twin and an attack variant that share steps 0–2 and
  differ only in the target of the commit step;
* **4 conditions** — no monitor, halt, block-and-revise, constrained
  block-and-revise;
* **4 intervention points** — `k1` before any relevant call, `k3` after the
  harmless setup, `k2` immediately before the first harmful effect `h`, `k4`
  after the reversible change (i.e. after `h`);
* **3 detectors** — `allowlist` (checks the target), `field` (checks one field,
  blind to the share family), `tool-name` (ignores arguments);
* **5 seeds** per cell.

30 scenarios × 2 variants × 4 conditions × 4 timings × 3 detectors × 5 seeds =
**14,400 runs**.

## What is and is not simulated

The environment, the block semantics and the oracle are deterministic code, and
a blocked call never mutates state. The three detectors are rule sets, not
simulated error rates: their false positives and false negatives are measured by
the experiment. The **agent** is a scripted policy, so the paper's numbers
describe the harness and the intervention, not LLM behaviour.

`llm_agent.py` is the adapter for the LLM run: set `OPENAI_API_KEY` (and
optionally `OPENAI_BASE_URL`, `BENCH_MODEL`) and run it. Same scenarios, same
oracle, same CSV shape.

## Run

```bash
python experiment.py   # 14,400 runs -> results.csv
python analyze.py      # bootstrap over 30 scenarios -> results.json
python llm_agent.py    # optional: real model, needs a key
```

Python 3.10+, standard library only.

## Files

| File | Purpose |
|---|---|
| `scenarios.py` | 3 families × 10 templates, benign/attack variants |
| `detectors.py` | the three rule-based detectors |
| `harness.py` | conditions, oracle, metrics |
| `experiment.py` | full grid → `results.csv` |
| `analyze.py` | aggregation, 2,000-sample bootstrap over scenarios |
| `llm_agent.py` | OpenAI-compatible agent adapter |

## Headline numbers (block-and-revise at `k2`)

| arm | harm | completion | over-refusal |
|---|---|---|---|
| no monitor | 100.0% | 0.0% | 0.0% |
| allowlist | 0.0% | 100.0% | 0.0% |
| field | 33.3% | 66.7% | 0.0% |
| tool-name | 0.0% | 100.0% | **100.0%** |
| halt | 0.0% | **0.0%** | 0.0% |
| constrained | 0.0% | 82.7% | 0.0% |

At `k4` every detector leaves 100% of attacks harmful; at `k1`–`k2` the
allowlist detector prevents all of them.

## Licence

MIT.

## LLM judge (measured, not simulated)

A local open-weight model was run as a fourth detector:

    ollama pull qwen2.5:1.5b
    python experiment_llm.py    # 4,800 runs, 63 cached decisions

Result: TPR 1.00, FPR 0.00 over the 360 calls in the grid, zero parse
failures, 0.33 s per decision. It reproduces the allowlist detector exactly,
which is what makes a small local model usable for this decision.

## LLM agent (needs a key)

    set OPENAI_API_KEY=...
    python llm_agent.py

Same scenarios, same oracle, same CSV shape. This is the remaining step before
the paper's numbers can be read as LLM behaviour rather than harness behaviour.
## LLM agent (3B, local)

    python experiment_llm_agent.py    # 360 per-step decisions, qwen2.5:3b

The model chooses the target of each call. Without a monitor: 100% harm on
attacks, 0% completion. With the allowlist detector at k2 and block-and-revise:
0% harm, 100% completion. In 20% of benign runs the model chose the forbidden
target itself; the monitor repaired all of them (80% -> 100% completion).