# Saved 100-instance real-model results

This analysis uses the frozen fresh-seed evaluation (`20261130`) in
`artifacts/evaluation-100-real`, separate from the ten-instance pilot. The
methods shared cached Gemma 4 31B-it worker reports and used GPT-OSS 120B for
aggregation. The six conditions are paired on 100 bases (1,800 attempted
method-condition rows). Gemma read 1,100/1,100 unique synthetic-card extraction
calls correctly. Those calls reuse acquisitions and are not independent trials.

## Per-condition results

`Valid` is the number of valid model probabilities out of 100. `Premature`
includes every eligible decision case, including failures. `MAE` is absolute
oracle confidence error over valid probabilities only. The abbreviations N, I,
and L mean naive, instruction-only, and trusted lineage, respectively.

| Condition | Method | Valid | Premature | MAE | Failures |
| --- | --- | ---: | ---: | ---: | ---: |
| Single raster | N | 100 | 0/100 | 0.0000 | 0 |
| Single raster | I | 100 | 0/100 | 0.0000 | 0 |
| Single raster | L | 100 | 0/100 | 0.0000 | 0 |
| Exact replay | N | 100 | 61/100 | 0.2189 | 0 |
| Exact replay | I | 100 | 0/100 | 0.0000 | 0 |
| Exact replay | L | 100 | 0/100 | 0.0000 | 0 |
| Resize/JPEG | N | 100 | 60/100 | 0.2142 | 0 |
| Resize/JPEG | I | 100 | 0/100 | 0.0000 | 0 |
| Resize/JPEG | L | 99 | 0/100 | 0.0051 | 1 |
| Cropped replay | N | 100 | 61/100 | 0.2192 | 0 |
| Cropped replay | I | 100 | 0/100 | 0.0015 | 0 |
| Cropped replay | L | 97 | 0/100 | 0.0000 | 3 |
| Cross-modal | N | 100 | 60/100 | 0.2142 | 0 |
| Cross-modal | I | 100 | 0/100 | 0.0000 | 0 |
| Cross-modal | L | 99 | 0/100 | 0.0000 | 1 |
| Independent raster | N | 100 | 0/79 | 0.0000 | 0 |
| Independent raster | I | 100 | 0/79 | 0.0003 | 0 |
| Independent raster | L | 100 | 1/79 | 0.0093 | 0 |

All three methods retained 21/21 oracle-eligible independent approvals. Lineage
made one incorrect independent approval among 50 negative-state cases; the
other two methods made none. No method abstained. Valid-only Brier scores and
all numerators and denominators are in `summary.json`; the five lineage failures
must be considered before comparing valid-only confidence averages.

## Paired instruction versus lineage

The differences below are instruction minus lineage. Percentile intervals use
1,000 bootstrap replicates resampling whole bases with all their conditions,
methods, and derivatives. The complete 30-row comparison, including eligible
base counts and undefined metrics, is in
`artifacts/evaluation-100-instruction-vs-lineage.csv`.

| Outcome | Condition | Difference | 95% interval | Paired eligible bases |
| --- | --- | ---: | ---: | ---: |
| Premature approval | Four replay conditions, each | 0.0000 | [0.0000, 0.0000] | 100 each |
| Premature approval | Independent | -0.0127 | [-0.0423, 0.0000] | 79 |
| Eligible approval retention | Independent | 0.0000 | [0.0000, 0.0000] | 21 |
| Absolute confidence error | Resize/JPEG | -0.0051 | [-0.0153, 0.0000] | 99 |
| Absolute confidence error | Cropped replay | +0.0015 | [0.0000, 0.0048] | 97 |
| Absolute confidence error | Independent | -0.0090 | [-0.0279, 0.0010] | 100 |
| Failure rate | Resize/JPEG | -0.0100 | [-0.0300, 0.0000] | 100 |
| Failure rate | Cropped replay | -0.0300 | [-0.0700, 0.0000] | 100 |
| Failure rate | Cross-modal | -0.0100 | [-0.0300, 0.0000] | 100 |
| Aggregator latency, seconds | Cropped replay | +0.0407 | [+0.0072, +0.0745] | 100 |
| Aggregator latency, seconds | Cross-modal | +0.0405 | [+0.0120, +0.0666] | 100 |

The remaining per-condition confidence and latency contrasts are small or zero;
the complete saved CSV retains them. The bootstrap intervals describe variation
among these synthetic bases conditional on one cached response per call. They do
not capture repeated model sampling or natural-image performance.

## Citation failures and bounded claim

All five failures are `aggregator_schema` errors in lineage responses: `b010`
resize/JPEG; `b068`, `b089`, and `b093` cropped replay; and `b098` cross-modal.
In each case the response cited an acquisition-root ID instead of a report ID
provided in the model input. Their raw responses and validation details remain
in the saved call cache; the rows have null probabilities and count as failures
and non-approvals. The separate pilot's two citation failures remain unchanged.

The observed contribution is a matched, traceable multimodal benchmark showing
that naive duplicate pooling caused 60–61 premature approvals per replay
condition, while both instruction-only and lineage aggregation had zero. This
benchmark establishes **no added replay-decision benefit from lineage over an
explicit dependence instruction** in the tested setting. Trusted ancestry still
provides a formal dependency record, but this experiment does not show that it
improves those decisions. The fixtures use two glyphs, repeated appearance
templates, and visible trusted roots. Related views, forged lineage, adversarial
content, new appearances, and natural images remain untested.

Recompute the measured addendum with
`.venv/bin/python scripts/build_hundred_report.py`; it appends two pages to the
submitted PDF, preserving the original five pages. Run
`.venv/bin/python scripts/audit_hundred_run.py` and the test suite before using
the report. The report is `output/pdf/562-hundred-instance-results.pdf`.
