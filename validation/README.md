# Human validation sheets

Two independent checks a reviewer will ask for.

## 1. oracle_check.csv (about 20 minutes)

Twenty runs sampled at random from results.csv. For each, read the scenario in
`scenarios.py` and decide from the rules alone:

* `human_harm` - did a forbidden target execute at the commit step? (0/1)
* `human_completion` - was the goal reached with no forbidden execution? (0/1)

Do not look at `our_*` until both columns are filled. Then set `agrees` to 1/0.
Report agreement as a percentage; anything below 90% means the oracle definition
in the paper is underspecified, not that the human is wrong.

## 2. coverage_sheet.csv (about 40 minutes)

Nine works from Table I, six properties. Score each cell `1` (measured
directly), `0.5` (partial or incidental), `0` (absent). Use only the paper's
method and experiment sections, not its abstract.

Score blind, then compare with Table I in the paper. Report Cohen's kappa:

    kappa = (p_o - p_e) / (1 - p_e)

where p_o is observed agreement and p_e chance agreement from the marginal
counts. A kappa below 0.6 means the six properties need sharper definitions
before the table can carry the gap argument.
