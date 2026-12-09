# Post-hoc canonical-lineage interface diagnostic

Prepared after examining the version 3 main-arm responses on December 6,
2026. **Exploratory, not confirmatory.** Version 3 trusted code grouped each
acquisition correctly, but its model-facing row listed all derivative
`evidence_ids`; GPT-OSS often returned a posterior consistent with counting
those IDs as separate support. Version 3 also used a weaker lineage-specific
instruction. These observations motivated a new interface test; do not merge
its outcomes into version 3's preregistered comparison.

The diagnostic reuses exactly the same cached Gemma worker reports and source
provenance for the first 20 bases. Trusted code sends one row per acquisition,
one representative `evidence_id` eligible for citation, and every worker
description in an `interpretations` list. Supporting call IDs remain in the
saved result but are not shown as extra evidence IDs to the aggregator. The
prompt explicitly says one row is one independent acquisition and each
observation is used once. Prior 0.5, reliability 0.75, threshold 0.90, source
seed, and GPT-OSS 120B endpoint are unchanged. Three response replicates per
base/condition measure response variation. This arm changes both prompt and
representation; it can test whether the interface is repairable, but cannot
identify which change caused any improvement.

Run a two-base gate, cache-only replay, then extend the same compatible run to
20 bases. Preserve failures and abstentions. Evaluator labels and oracle values
are joined only after model calls. The two-base gate is operational, not a
prompt-tuning set. No paid fallback or smaller model is used.

On December 9, the same saved 20-base run was extended to all 100 original
source bases at the user's request. The prompt, representation, model, seed,
and three-response setting were held fixed. This remains a post-hoc exploratory
diagnostic on the already inspected source bases, not a new held-out or causal
test. The extension resumes the same checkpoint and cache; its additional
cases can be compared with the 100-base stress main arm using the same worker
call IDs. The first 20 bases also retain response-level pairing to the stress
repeat arm.

The extension completed all 900 attempts and replayed from cache: 900 valid
probabilities, no abstentions, and no schema failures. In both one-root
conditions, there were no premature approvals among 300 responses each (100
bases x three responses). The independent-root control retained all 63 of 63
oracle-eligible approvals and made one premature approval among 237
oracle-ineligible responses. That error was `b048`, replicate 1: the three
independent worker observations were zero, the oracle was 1/28, and the model
returned 27/28 with valid citations. Replicates 0 and 2 for that same base
returned approximately 1/28. This is a probability error, not a missing root
or schema failure. The earlier first-20 zero-error result remains true as a
subset, but no longer describes the complete diagnostic. Do not treat 300
responses as 300 independent base instances.

Local analysis and request audit:

```sh
.venv/bin/python scripts/analyze_canonical_lineage.py artifacts/canonical-lineage-20261206-complete artifacts/provenance-stress-20261205-v3-repeat-complete --main-output artifacts/provenance-stress-20261205-v3-main-complete --expected-bases 100
```

```sh
python3 scripts/run_canonical_lineage_diagnostic.py --source artifacts/evaluation-100-real --config configs/jetstream-vision.json --output artifacts/canonical-lineage-20261206 --instances 2 --replicates 3
python3 scripts/run_canonical_lineage_diagnostic.py --source artifacts/evaluation-100-real --config configs/jetstream-vision.json --output artifacts/canonical-lineage-20261206 --instances 2 --replicates 3 --replay-only
python3 scripts/run_canonical_lineage_diagnostic.py --source artifacts/evaluation-100-real --config configs/jetstream-vision.json --output artifacts/canonical-lineage-20261206 --instances 20 --replicates 3
python3 scripts/run_canonical_lineage_diagnostic.py --source artifacts/evaluation-100-real --config configs/jetstream-vision.json --output artifacts/canonical-lineage-20261206 --instances 100 --replicates 3
python3 scripts/run_canonical_lineage_diagnostic.py --source artifacts/evaluation-100-real --config configs/jetstream-vision.json --output artifacts/canonical-lineage-20261206 --instances 100 --replicates 3 --replay-only
```
