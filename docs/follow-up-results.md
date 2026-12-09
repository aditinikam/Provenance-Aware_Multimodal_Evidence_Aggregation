# Follow-up experiment results

Updated December 5, 2026. These exploratory tests are separate from the
frozen 100-base poster result. See the frozen protocols in
`provenance-stress-run.md` and `vision-generalization-run.md`.

## Vision extraction on new appearances

| Image stratum | Distinct images | Responses per image | Valid responses | Correct responses | Abstentions | Failures |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Held-out font glyphs | 20 | 3 | 60 | 60 | 0 | 0 |
| Selected natural cat/dog photos | 8 | 3 | 24 | 24 | 0 | 0 |

Photo credits and licenses: `natural-photo-attribution.md`.

Both runs passed two-image operational gates and full cache-only replay.
All three responses agreed with the evaluator label for each of the 20 font
images and each of the eight photos.
Evaluator labels were joined only after model responses were saved. The
natural-photo requests excluded filenames and source metadata. The font
glyphs differ from the original seven-segment template, but remain simple
synthetic images. The eight Commons photos are a small, easy convenience
sample on a **different** classification task. Repeated responses from one
image are dependent, so these are not 84 independent test images. Neither
result establishes natural-image aggregation or broad vision reliability.

## Deterministic trusted-root comparator

On the original 100-base cached worker reports, deterministic root grouping
followed by the stipulated Bayesian update produced 600 valid base-condition
probabilities, with zero mean absolute oracle error in each of six conditions.
It made zero premature approvals and retained 21 of 21 eligible independent
approvals. This comparator used the cached Gemma readings and known prior,
likelihood, and trusted roots. It did not make new model calls. Its exact
agreement is expected because all 1,100 cached extraction calls were correct
on the original synthetic cards; it does not solve unknown reliability or
conflicting-interpretation problems.

## Opaque-ancestry aggregator stress: version 3 main arm

The main arm completed **900 of 900** paired attempts on 100 bases and replayed
entirely from cache: 898 valid probabilities and two naive citation-schema
failures. A local audit checked complete base/condition/method coverage,
matching cached worker observations **and descriptions** across methods,
opaque acquisition IDs, and absence of evaluator fields in requests.
The saved local analysis, CSVs, plot, and raw cache are in
`artifacts/provenance-stress-20261205-v3-main-complete`.

| Condition | Naive premature approvals | Instruction premature approvals | Lineage premature approvals | Valid outputs and failures |
| --- | ---: | ---: | ---: | --- |
| Three reports, one root | 59 of 100 | 0 of 100 | 60 of 100 | Naive 99 valid, 1 failure; guided methods 100 valid each |
| Six reports, one root | 60 of 100 | 0 of 100 | 60 of 100 | Naive 99 valid, 1 failure; guided methods 100 valid each |
| Three independent roots | 0 of 79 | 0 of 79 | 1 of 79 | All methods 100 valid; all retained 21 of 21 eligible approvals |

The two naive failures were one-character citation-ID errors: `b020` in the
three-report condition and `b073` in the six-report condition. Both raw
responses and failed attempts remain in the saved cache and decision
denominators. The model-visible lineage rows had been correctly grouped by
trusted root, yet listed every derivative `evidence_id` inside each group.
For positive one-root cases, the aggregator commonly returned the posterior
for three or more independent positives, just as naive pooling did. For
example, `b000`'s six-report lineage probability was 0.9986 while the oracle
was 0.75. This is a **model-facing consolidation interface failure** in this
version, not a failure to recover trusted ancestry.

Instruction-minus-lineage paired premature-approval differences were -0.60
in both one-root conditions, with whole-base percentile bootstrap intervals
[-0.69, -0.50]. Mean absolute oracle error was 0.0000 versus 0.2121 for
three reports and 0.0015 versus 0.2487 for six reports (instruction versus
lineage, among valid probabilities). On the independent control, instruction
made no premature approvals and lineage made one; the paired rate difference
was -1/79, with interval approximately [-0.040, 0]. These intervals resample
the 100 synthetic bases and hold cached worker reports fixed; they do not
describe new vision draws or broad real-world performance.

**Interpretation limit:** version 3 instruction received an explicit graph
traversal instruction, while lineage received a shorter statement that its
reports were already consolidated. The lineage model also saw multiple
derivative citation IDs per group. Thus the difference cannot isolate the
benefit of trusted ancestry from prompt and interface design. A separately
labeled post-hoc diagnostic, specified in `canonical-lineage-diagnostic.md`,
tests a one-citation-per-root interface without revising the frozen main arm.
The separate 20-base response-repeat arm also completed and replayed from
cache: 540 attempts, 539 valid probabilities, one lineage model abstention,
and no schema failures. Across three responses per base, premature approvals
were 30 of 60 (naive), none of 60 (instruction), and 30 of 60 (lineage) for
three one-root reports. With six one-root reports they were 30 of 60, 1 of
60, and 31 of 60. For the independent control they were none of 42, 1 of
42, and 1 of 42; all three methods retained all 18 eligible responses.
Instruction's approval decision varied across replicates for one base in the
six-report condition and one base in the independent control. Lineage varied
for one base in those conditions. The three-report lineage condition had one
abstention; its valid-probability denominator is 59, while its decision
denominator remains 60. These repeated responses show some aggregator
variation but are clustered within 20 synthetic bases. The saved repeat-arm
analysis is in `artifacts/provenance-stress-20261205-v3-repeat-complete`.

The first version's two-base gate returned 54 valid outputs but failed cache
replay because graph node order depended on Python set iteration; it is
excluded. Version 2 replayed, but lineage omitted worker descriptions that
instruction received. Its 928 saved rows are preserved and excluded from
method conclusions. No result from either excluded version is pooled here.

## Post-hoc canonical-lineage interface diagnostic

After inspecting version 3, we changed the model-facing lineage interface in
a **separate exploratory arm**: trusted code still grouped the same cached
worker reports, but supplied one representative citation ID per acquisition
and explicitly instructed the model to use each row once. All worker
descriptions remained available. The first 20 bases were run with three
responses per condition and paired to the repeat arm by base, condition,
replicate index, and worker call IDs. The 180 attempts were all valid, with
zero failures or abstentions, and replayed from cache. The local audit found
no derivative ID lists or evaluator fields in model requests.

| Condition | Premature approvals | Valid outputs | Legitimate independent approvals |
| --- | ---: | ---: | ---: |
| Three reports, one root | none of 60 | 60 of 60 | Not applicable |
| Six reports, one root | none of 60 | 60 of 60 | Not applicable |
| Three independent roots | none of 42 | 60 of 60 | 18 of 18 |

Mean absolute oracle error was zero in both one-root conditions and about
0.00002 in the independent condition. No base changed approval decision
across its three diagnostic responses. The saved requests and analysis are in
`artifacts/canonical-lineage-20261206-complete`.

This diagnostic shows that a better model-facing consolidation format is
possible on these cached synthetic reports. It changes both prompt wording
and citation representation after the version 3 results were seen, so it is
**not** a confirmatory estimate of either change's separate effect, and its
20-base sample does not establish broad reliability. The deterministic
trusted-root baseline remains the simpler exact solution when the likelihood
model and ancestry are known.

### December 9 extension to all 100 bases

The same prompt, model, input format, seed, and three-response setting were
resumed on all 100 original bases. All 900 attempts completed and replayed
from cache: 900 valid probabilities, no abstentions, no failures. In each
one-root condition, there were **0/300 premature approvals** (100 bases x
three responses). In the three-independent-root control, **63/63 eligible
approvals** were retained, but **1/237 ineligible responses** prematurely
approved. The error was `b048`, replicate 1: it returned 27/28 for three zero
observations whose acquisition oracle was 1/28; the other two responses on
that case returned approximately 1/28. These are response counts clustered
within 100 bases. The earlier 20-base table above remains a correct subset,
not the full diagnostic result. The extension reuses already inspected bases
and remains post-hoc; it does not isolate prompt wording from citation format
or establish general reliability. Saved output:
`artifacts/canonical-lineage-20261206-complete`.

No smaller aggregator was tested: the user chose to use only the verified
GPT-OSS 120B lab endpoint.
