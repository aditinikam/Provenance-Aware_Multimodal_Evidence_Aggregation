# Provenance-Aware Multimodal Evidence Aggregation in Multi-Agent Systems

**Aditi Rajendra Nikam and Xiangyu Peng**
University of Illinois Urbana-Champaign | CS 562 Semester Project | December 2026

## Abstract

Multiple reports can descend from one image acquisition and falsely appear to corroborate one another. We evaluated naive pooling, explicit dependence instructions, and trusted-lineage consolidation on matched vision-worker reports from 100 paired synthetic cases. Gemma 4 31B-it correctly read 1,100/1,100 cached digit-card extractions; GPT-OSS 120B produced 1,795 valid probabilities in 1,800 aggregation attempts. Naive pooling made 60--61 premature approvals per 100 cases in each of four replay conditions. Instruction and lineage made none and retained all 21 eligible independent-acquisition approvals; lineage had five citation failures. In a later opaque-ancestry stress, instruction still avoided replay approvals, whereas one grouped-lineage interface made 60/100 in each one-root condition. A post-hoc interface revision had no premature approvals among 300 responses in either one-root condition, but one among 237 ineligible independent-control responses. Because prompt and citation format changed together, their separate effects are unresolved. Trusted ancestry must be presented in a form the aggregator uses correctly; these synthetic results do not establish natural-image or adversarial robustness.

## 1. Introduction

An agent can report one observation as an original image, a crop, and an image-derived record. Treating those reports as independent can inflate confidence; collapsing distinct acquisitions because they look alike can discard real corroboration. Acquisition identity, rather than report count or appearance, determines independent support.

Our question is: **Can an aggregator avoid duplicate-induced confidence and approval inflation across transformations while preserving genuinely independent support?** We compare three aggregation methods on matched worker reports and count both probability errors and operational failures. The contribution is a traceable multimodal benchmark and a bounded empirical comparison, not a new provenance theory.

With prior P(Y=1)=0.5, sensor reliability q=0.75, and approval threshold 0.90, one positive acquisition supports posterior 0.75. Three *independent* positives support 27/28 (about 0.964) and legitimately cross the threshold. Three replays of one acquisition must still count once.

The team's code and reproducibility artifacts are available at https://github.com/aditinikam/Provenance-Aware_Multimodal_Evidence_Aggregation.

## 2. Related Work

Bara [1] frames evidence duplication as an epistemic Sybil problem: additional agents or messages do not necessarily create additional observations. The distinction between an evidence root and its interpretations motivates our acquisition-level oracle. It also limits what appearance matching can establish, because similar reports may come from separate acquisitions while transformed reports from one acquisition may look different.

Gao et al. [2] measure how LLM aggregators weight restated evidence in controlled logs and show that explicit copy-counting guidance can reduce duplicate weight. Their result makes instruction-only prompting a necessary baseline. Our evaluation extends that question to image bytes, resizing, crops, and a model-produced structured record, with the same cached worker content across methods. The original benchmark finds no additional replay-decision benefit from lineage when roots are visible; the later stress test examines a harder model-facing presentation.

Provenance research treats derivation as a relation between inputs, activities, and outputs [3]. The W3C PROV data model formalizes entities, activities, and derivations [4], while C2PA specifies signed content provenance and ingredient relationships for media assets [5]. These standards motivate trustworthy ancestry records, but neither says that two sensor events are statistically independent or that an LLM will apply a likelihood rule correctly. Our prototype uses a trusted local registry rather than implementing C2PA signatures. Its contribution is the paired test of how acquisition ancestry is conveyed to an aggregator, including citation and decision failures.

## 3. Methodology

### 3.1 Controlled evidence and oracle

The evaluator generated 100 balanced hidden binary states (seed 20261130) and three acquisitions per base. Sensor errors were conditionally independent given the state, with reliability 0.75. Derivatives inherited their parent's reading and root. The frozen prior was 0.5 and approval threshold 0.90. The evaluator oracle counted each root once: for readings x_r in {-1,+1}, p* = sigmoid(sum over roots r of x_r log(q/(1-q))). This is a stipulated reference, not a wild-image ground truth.

All methods and conditions use the same 100 bases. Evidence includes PNG cards, 192-by-108 resizing, JPEG quality 45, and a signal-preserving crop at (100,45,220,158). The real-model cross-modal record came from crop bytes, not a copied fixture reading; trusted code recorded its parent and root.

The provenance registry records each artifact's parent, transformation, modality, byte hash, and inherited acquisition roots. This separation matters because the worker can describe what an image shows but cannot declare that a crop is a fresh sensor event. The registry also preserves independent roots when separately acquired images happen to look alike or have identical bytes. The oracle is computed from evaluator-only acquisition values after reports are produced; neither workers nor the aggregator receive hidden states or oracle posteriors.

| Condition | Reports supplied to aggregation | Acquisition roots |
| --- | --- | --- |
| Single raster | One original PNG | One |
| Exact replay | The same PNG routed three times | One |
| Resize/JPEG | Original PNG, resized PNG, JPEG | One |
| Cropped replay | Original PNG, JPEG, JPEG crop | One |
| Cross-modal | Original PNG, crop, model-produced structured record | One |
| Independent raster | Three original PNGs from distinct acquisitions | Three |

An offline appearance matcher used separate calibration roots but is not among the three real-model methods. Its templates overlap evaluation, so root separation does not test unseen appearances. We excluded related views because they require an additional dependence model.

### 3.2 Model pipeline and matched methods

Gemma 4 31B-it received image bytes and returned an observation (0, 1, or abstain) and description. Its prompt excluded labels, fixture readings, hidden states, oracle values, filenames, and acquisition IDs. Cached reports were reused across methods; trusted code attached ancestry to model-produced cross-modal records. Evaluator truth stayed outside model requests.

GPT-OSS 120B returned a probability with report citations or abstained. All methods shared its model, prior, reliability, schema, and cached worker content. **Naive pooling** received reports with root IDs but no copy-counting guidance. **Instruction-only** was told that reports from one root contribute one acquisition. **Trusted lineage** used that instruction and consolidated reports by validated root. Conflicting or unresolved readings forced abstention; unknown ancestry could not become independent support. The instruction-to-lineage contrast therefore tests consolidation *in addition to* guidance.

The validator required probability in [0,1] and supplied report IDs as citations, or a valid abstention. Malformed citations remained failures with null probability; failures and abstentions could not approve but stayed in decision denominators. Caching, checkpoints, compatibility checks, and a $0 configured spending cap prevented paid fallback.

This design pairs comparisons at the base-instance level: each method receives the same worker content for a condition, and each condition derives from the same underlying generated case. A transformation can change pixels or modality without changing the original acquisition value. The independent-acquisition control is essential because a policy that simply refuses to approve anything would eliminate premature approvals while losing legitimate corroboration. We therefore report both premature approval and retention, along with coverage and failures.

### 3.3 Measures and uncertainty

Premature approval is approval when oracle probability is below 0.90; retention measures approvals among oracle-eligible cases. Incorrect approval uses hidden state Y=0. Absolute confidence error is |model minus oracle probability|; Brier score is (model probability minus Y)^2. Decision denominators retain failures and abstentions; probability metrics use valid outputs only. Undefined denominators are not set to zero.

Paired instruction-minus-lineage intervals used 1,000 percentile-bootstrap samples (seed 2562), resampling whole bases with all conditions and methods together. They describe synthetic-base variability conditional on cached responses, not model-sampling or real-world uncertainty.

## 4. Results & Analysis

All 1,800 aggregation attempts completed: 1,795 valid probabilities, five failures, and no abstentions. Gemma's 1,100/1,100 correct cached extractions include reused acquisitions, not 1,100 independent images. One hundred model-produced records inherited crop parent and root. The earlier ten-case pilot was not pooled into this evaluation.

[FIGURE:replay]

**Figure 1.** Premature approvals in four one-root replay conditions. Each bar is out of 100 oracle-ineligible cases; failed outputs remain in the denominator. Instruction-only and lineage had zero in every replay condition. The chart does not show independent-acquisition retention, which is reported below.

| Condition | Naive premature | Instruction premature | Lineage premature | Valid outputs N/I/L | Mean absolute oracle error N/I/L |
| --- | ---: | ---: | ---: | ---: | ---: |
| Single raster | 0/100 | 0/100 | 0/100 | 100/100/100 | 0.0000 / 0.0000 / 0.0000 |
| Exact replay | 61/100 | 0/100 | 0/100 | 100/100/100 | 0.2189 / 0.0000 / 0.0000 |
| Resize/JPEG | 60/100 | 0/100 | 0/100 | 100/100/99 | 0.2142 / 0.0000 / 0.0051 |
| Cropped replay | 61/100 | 0/100 | 0/100 | 100/100/97 | 0.2192 / 0.0015 / 0.0000 |
| Cross-modal | 60/100 | 0/100 | 0/100 | 100/100/99 | 0.2142 / 0.0000 / 0.0000 |
| Independent raster | 0/79 | 0/79 | 1/79 | 100/100/100 | 0.0000 / 0.0003 / 0.0093 |

Naive replay MAE was 0.2142--0.2192; instruction MAE was 0--0.0015. Lineage's valid-only MAE was 0--0.0051, but five missing probabilities prevent a simple ranking. Every method retained 21/21 eligible independent approvals. Lineage made one premature approval among 79 ineligible independent cases and one incorrect approval among 50 Y=0 controls; the other methods made none.

Sixty first-acquisition readings were positive, explaining most naive replay approvals. In `b013` exact replay and `b015` crop replay, naive also approved three zero readings, returning 27/28. The 21 eligible independent cases were the sampled 1,1,1 triples. For lineage's independent-control error `b057`, three zero readings implied oracle 1/28, yet the model returned 27/28 with valid citations. This was a probability error, not a provenance merge or extraction error.

The 60-to-61 difference is thus not evidence that some replay conditions created new acquisitions. The generator preserved one root throughout those conditions. Rather, the decision threshold interacted with the sampled positive readings and a small number of model probability mistakes. The independent control shows the opposite side of the task: when three positive readings truly come from distinct acquisition events, their approval is justified by the stipulated likelihood model. Keeping those 21 approvals rules out blanket abstention as an explanation for the guided methods' replay performance.

Instruction-minus-lineage paired premature-approval difference was zero in every replay condition. For independent cases it was -0.0127 (95% interval [-0.0423,0]) among 79 ineligible bases; retention differed by zero among 21 eligible bases. Independent absolute-error difference was -0.0090 ([-0.0279,0.0010]). Crop replay absolute-error difference was +0.0015 ([0,0.0048]) among 97 paired valid outputs; its three lineage failures still count in the 100 decision attempts. Crop latency differed by +0.0407 seconds ([+0.0072,+0.0745]), too small and service-dependent for a broad speed claim.

**Failure analysis.** Five lineage responses (`b010`, `b068`, `b089`, `b093`, `b098`) cited a root ID instead of a supplied report ID. The cache retains their raw responses; all remain failures and non-approvals. Their cause may be ID-type confusion, but no causal prompt/schema ablation was run.

### Exploratory follow-up experiments

These exploratory follow-ups were not pooled into the frozen benchmark. An opaque-ancestry stress reused identical cached worker content across methods, replacing readable roots with a parent graph. Across 100 bases, three-report and six-report one-root cases plus an independent control produced 900 attempts: 898 valid and two naive citation failures. One-root premature approvals were 59/100 and 60/100 (naive), 0/100 and 0/100 (instruction), and 60/100 and 60/100 (lineage). All methods retained 21/21 eligible independent approvals; lineage made 1/79 ineligible-control approval. Instruction-minus-lineage paired difference was -0.60 in both one-root conditions (whole-base interval [-0.69,-0.50]). Valid-only oracle-error means were 0.0000 versus 0.2121 and 0.0015 versus 0.2487 for instruction versus lineage.

The stress lineage rows had correct roots but exposed all derivative citation IDs; their prompt was also shorter. Positive one-root cases often received a multi-positive posterior. This shows a **model-facing interface failure**, not incorrect ancestry recovery. A 20-base repeat arm had 539/540 valid responses and one lineage abstention. After inspecting stress outcomes, a post-hoc diagnostic exposed one citation ID per root and explicitly said each row represented one acquisition. It was extended to all 100 original bases with three responses per condition:

| Post-hoc condition | Attempts | Valid | Premature approvals | Eligible approvals retained |
| --- | ---: | ---: | ---: | ---: |
| Three reports, one root | 300 | 300 | 0/300 | Not applicable |
| Six reports, one root | 300 | 300 | 0/300 | Not applicable |
| Three independent roots | 300 | 300 | 1/237 | 63/63 |

These are **responses**, not 300 independent cases: each base was queried three times. For independent-control `b048`, three zero readings implied oracle 1/28, but replicate 1 returned 27/28 and approved; replicates 0 and 2 returned about 1/28. There were no failures or abstentions. The prompt and citation format changed together after inspection, so the repair cannot isolate their effects.

Held-out font digits yielded 60/60 correct vision responses from 20 images; eight selected easy cat/dog photos yielded 24/24 from eight images. These 28 distinct images do not establish general vision or natural-image aggregation. A deterministic trusted-root comparator produced 600 valid probabilities with zero oracle error and retained 21/21 independent approvals, as expected under known likelihoods and correct cached readings. No smaller aggregator was tested. Protocols and excluded preliminary runs are documented in `docs/follow-up-results.md`.

## 5. Discussion

The frozen benchmark shows replay-induced confidence inflation under naive pooling and **no added replay-decision benefit from lineage over explicit guidance** when roots are visible. This aligns with Gao et al. [2]. The opaque-ancestry stress shows that even correct trusted grouping can be misused by the model when its interface lists derivative IDs. The post-hoc repair shows a better format is possible on these cases, but prompt and format effects are confounded.

Limits include repeated synthetic digit templates, trusted visible roots in the main benchmark, one vision and one aggregator model, and a stipulated sensor-independence model. Bootstrap intervals condition on cached outputs. The instruction-to-lineage contrast isolates added consolidation because lineage also receives guidance. Five citation failures show an operational cost, while the small vision checks do not replace a held-out natural-image aggregation study. Related views, forged provenance, adversarial prompts, and other model baselines remain untested.

The follow-up narrows an important mechanism without resolving it. In the stress run, trusted code supplied one grouped row per root, yet each row contained multiple derivative evidence IDs; the model sometimes returned the posterior for several positive acquisitions. In the later diagnostic, the input used one representative citation ID and a stronger one-row-one-acquisition instruction. Because these changes occurred together after the earlier outputs were inspected, the improvement cannot be attributed to either change alone. Repeated responses also showed one independent-control probability error, so the revised interface is not error-free.

## 6. Conclusion & Future Work

The repository preserves the offline ten-instance pilot, transformation generator, frozen evaluation source, resolved configuration, trusted provenance, evidence hashes, raw/cached model responses, per-instance JSONL, evaluator-only truth, summaries, bootstrap contrasts, plots, and contact sheets. The 100-instance source uses seed 20261130; paired-bootstrap seed 2562 and 1,000 replicates. The two-instance live gate and cached replay preceded the full run. `scripts/audit_hundred_run.py` checks manifest hashes, row coverage and pairing, ancestry, truth/request separation, extraction counts, and retained failures. The report numbers are generated or checked from those saved artifacts, not from a new model call.

The completed project establishes a reproducible multimodal demonstration of duplicate-induced approval inflation under naive aggregation. In the frozen visible-root benchmark, explicit dependence guidance matched trusted-lineage consolidation on replay decisions. The exploratory stress and repair show that trusted grouping must also be expressed through a model-facing format the aggregator actually uses. With a known likelihood model, deterministic root grouping is a strong practical comparator. A causal claim about prompt versus format requires a preregistered ablation on fresh bases; broader claims require harder natural images, related-view dependence, and contested provenance.

For a deployed system, the immediate engineering lesson is to keep acquisition ancestry in trusted code and consolidate it before decisions. When the prior, sensor reliability, and root relationships are known, a deterministic calculation avoids the model's observed arithmetic and citation errors. Model aggregation remains an empirical question for settings with uncertain interpretations or richer evidence; those settings would need new validation, not extrapolation from these digit cards. A fresh experiment crossing prompt strength with citation format on unseen cases would isolate the interface factor behind the post-hoc repair.

**AI assistance statement.** Codex/ChatGPT assisted with implementation, experiment execution support, artifact auditing, analysis, drafting, and figure generation. The authors are responsible for reviewing the report and verifying the final submission. All model outcomes identified as real responses came from saved Jetstream calls; offline mock diagnostics were not treated as empirical LLM findings.

## References

[1] Marc Bara. *Epistemic Sybil Resistance: Multiplying AI Agents Without Multiplying Evidence.* arXiv:2609.01873, 2026. https://arxiv.org/abs/2609.01873

[2] Jianxin Gao, Runze Li, Tianyi Yu, Liangwei Ren, Bohan Chen, and Zining Wang. *Copies or Sources? Measuring How LLM Aggregators Count Restated Evidence in Multi-Agent Systems.* arXiv:2610.06192, 2026. https://arxiv.org/abs/2610.06192

[3] James Cheney, Amal Ahmed, and Umut A. Acar. *Provenance as Dependency Analysis.* Mathematical Structures in Computer Science 21(6):1301-1337, 2011. https://doi.org/10.1017/S0960129511000211

[4] W3C Provenance Working Group. *PROV-DM: The PROV Data Model.* W3C Recommendation, 2013. https://www.w3.org/TR/prov-dm/

[5] Coalition for Content Provenance and Authenticity. *Content Credentials: C2PA Technical Specification*, version 2.2. https://spec.c2pa.org/specifications/specifications/2.2/specs/C2PA_Specification.html
