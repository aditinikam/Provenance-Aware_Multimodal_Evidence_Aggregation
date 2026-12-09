# Opaque-ancestry aggregation stress experiment

Version 3 frozen after auditing the version 2 treatment inputs. Version 1
failed replay because graph order depended on Python set iteration. Version 2
replayed, but lineage omitted worker descriptions that instruction received;
its partial run is preserved and excluded from method conclusions. Version 3
sorts graph nodes and includes the same descriptions in lineage's consolidated
`interpretations` list. This is a **new
exploratory experiment**, separate from the completed 100-base evaluation and
its poster. It reuses that evaluation's cached Gemma worker reports, so it
tests the aggregator's use of ancestry, **not new vision extraction**.

Source: `artifacts/evaluation-100-real`, hashed worker reports, provenance,
and result rows. Seed: `20261205`. Model: Jetstream `gpt-oss-120b` at the
previously used lab endpoint, with no paid fallback. Prior 0.5, symmetric
reliability 0.75, approval threshold 0.90. Three matched methods: naive,
instruction with opaque parent graph, and trusted-root consolidation. Three
conditions per base: three reports from one root, six reports from one root,
and three independent-root reports. The six-report condition uses two
independent cached extraction responses from the original PNG plus one each
from resize, JPEG, crop, and model-generated record. Thus the report contents
are fixed across methods. Report and ancestry IDs are seeded opaque hashes,
and graph nodes are shuffled. The instruction arm receives the accurate graph
and marked acquisition nodes; lineage receives trusted consolidation. The
naive arm receives reports without ancestry. This tests graph traversal and
longer report sets; it does **not** test missing or forged provenance, new
visual appearances, or truly long contexts.

One call per method/condition/base/replicate is cached separately. Run a
100-base main arm with one response per prompt and a separate 20-base repeat
arm with three responses per prompt. Both arms use the same frozen version 3
code and prompts, with distinct output/cache directories. Start each arm with
two bases, inspect request separation and failures, then extend. The gates are for
operational validation, not tuning prompts based on accuracy. If a call has
unknown outcome, do not resend it. Pair methods within each base and
replicate. Decision denominators retain failures and abstentions. Valid-output
confidence comparisons identify their coverage. No posterior or hidden label
enters a request; these are joined only after the model call.

VM command, from the copied project root:

```sh
python3 scripts/run_provenance_stress.py --source artifacts/evaluation-100-real --config configs/jetstream-vision.json --output artifacts/provenance-stress-20261205-v3-main --instances 2 --replicates 1
python3 scripts/run_provenance_stress.py --source artifacts/evaluation-100-real --config configs/jetstream-vision.json --output artifacts/provenance-stress-20261205-v3-main --instances 2 --replicates 1 --replay-only
# After auditing the main gate, extend to 100 bases:
python3 scripts/run_provenance_stress.py --source artifacts/evaluation-100-real --config configs/jetstream-vision.json --output artifacts/provenance-stress-20261205-v3-main --instances 100 --replicates 1
# Separate repeat arm, same code/prompt, first two then 20 bases:
python3 scripts/run_provenance_stress.py --source artifacts/evaluation-100-real --config configs/jetstream-vision.json --output artifacts/provenance-stress-20261205-v3-repeat --instances 2 --replicates 3
python3 scripts/run_provenance_stress.py --source artifacts/evaluation-100-real --config configs/jetstream-vision.json --output artifacts/provenance-stress-20261205-v3-repeat --instances 20 --replicates 3
```

Smaller-model testing is a separate arm because the current client freezes
the verified Gemma/GPT-OSS model pair. A smaller endpoint and allocation must
be confirmed before changing that boundary. Natural-image and held-out glyph
tests likewise need a new, independently labeled source dataset.
