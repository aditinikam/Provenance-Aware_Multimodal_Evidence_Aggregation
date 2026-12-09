# Follow-up experiments: preregistration draft

Status: **exploratory follow-up execution complete** for the opaque-ancestry
stress test, held-out font and small natural-photo vision checks, repeated
aggregator responses, and deterministic comparator. The smaller-model arm was
omitted at the user's direction. The completed 100-base Jetstream evaluation
and poster remain frozen. See `provenance-stress-run.md`,
`vision-generalization-run.md`, `canonical-lineage-diagnostic.md`, and
`follow-up-results.md` for actual protocols, results, and limitations. Do not
silently mix their outcomes with the current poster or report.

## Research question and comparison

Test whether instruction-only aggregation continues to match trusted-lineage
consolidation when provenance is harder to use, and whether the vision worker's
perfect score depends on the repeated two-glyph templates. Keep naive pooling,
instruction-only, and trusted-lineage methods paired on identical cached worker
reports. Add a deterministic trusted-root Bayesian comparator. The comparator
is a systems baseline, not an LLM response; label it separately in every table.

## Provenance stress test

Create a **new** dataset and output directory with a published seed and hashed
manifest. Keep the original 100-base dataset untouched. For each acquisition,
generate three and six report variants through two to four logged operations
(resize, crop, recompress, and image-to-record conversion). Assign opaque report
identifiers so roots cannot be recovered by parsing the ID string. In the
instruction arm, provide a visible but longer, shuffled parent-edge list. In the
lineage arm, trusted code resolves those edges and supplies one consolidated
observation per acquisition. Both arms receive the same worker observations;
the manipulation is the form and amount of ancestry information. Do **not**
claim this tests unavailable or forged provenance: the instruction arm still
has correct metadata. Include independent acquisitions with similar images,
and copies of one acquisition with visually different derivatives. Check that
unknown ancestry and conflicting root readings abstain. Freeze prompts and
configuration after a two-base integration check and before evaluation.

## Vision generalization set

Split appearances by **template family**, not only by acquisition root. Use a
new held-out glyph style family first. A natural-image extension needs images
with an auditable binary observation task, explicit licensing, independent
acquisition records, and evaluator-only labels. Define the observation rule
before choosing images; avoid interpreting semantic similarity as common
acquisition. Keep naturally ambiguous items visible as abstentions or errors.
The synthetic and natural-image strata must be reported separately. Neither
stratum should be pooled into the earlier two-glyph result.

## Model and response variation

Repeat each selected worker and aggregator request at least three times with
fixed documented settings and distinct replicate IDs. Cache every raw response;
retain schema failures, abstentions, token usage, latency, and any provider
error. A smaller aggregator must be confirmed to support the required schema
and fit the lab allocation before live use. Compare methods within each common
worker replicate, then report both across-base and across-response variability.
Do not silently retry an unknown-outcome timeout or use a paid fallback.

## Deterministic systems comparator

`scripts/deterministic_baseline.py` reads saved worker observations and trusted
provenance. It groups reports by acquisition root, abstains on unresolved or
conflicting interpretations, and applies the stipulated prior and sensor
reliability once per distinct root. It uses oracle probabilities and labels
only after estimation, for evaluation. Run it on the frozen dataset with:

```sh
.venv/bin/python scripts/deterministic_baseline.py \
  --source artifacts/evaluation-100-real \
  --output artifacts/evaluation-100-deterministic
```

This diagnostic tests the known Bayesian task on cached model observations. It
does not show how the system would learn reliability, resolve contradictory
reports, or handle uncertain observations in deployment. Its exact match with
the evaluator oracle on this dataset is expected when all cached readings are
correct; it is not evidence of vision generalization.

## Analysis and decision gates

Before live execution, freeze seeds, templates, acquisition dependence,
prompts, model IDs, versions, sampling settings, request budget, and approval
threshold. Require a two-base live gate plus network-free replay and audit.
Preserve complete cases, failures, and abstentions in decision denominators.
Report premature and incorrect approvals, legitimate-approval retention,
absolute oracle error with valid-output coverage, citation failures, latency,
and vision accuracy against evaluator-only labels. Compare instruction versus
lineage with paired differences and intervals that resample whole base
instances, keeping all conditions, derivatives, and replicates together.
Report undefined metrics explicitly. Do not choose a winning method from a
post-hoc subset or claim general real-world effectiveness.

The current repository has no held-out natural-image dataset or verified
smaller-model endpoint. Those are prerequisites for the corresponding live
experiments, and no model calls are authorized by this design document.
