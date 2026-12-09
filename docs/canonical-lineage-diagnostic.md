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

```sh
python3 scripts/run_canonical_lineage_diagnostic.py --source artifacts/evaluation-100-real --config configs/jetstream-vision.json --output artifacts/canonical-lineage-20261206 --instances 2 --replicates 3
python3 scripts/run_canonical_lineage_diagnostic.py --source artifacts/evaluation-100-real --config configs/jetstream-vision.json --output artifacts/canonical-lineage-20261206 --instances 2 --replicates 3 --replay-only
python3 scripts/run_canonical_lineage_diagnostic.py --source artifacts/evaluation-100-real --config configs/jetstream-vision.json --output artifacts/canonical-lineage-20261206 --instances 20 --replicates 3
```
