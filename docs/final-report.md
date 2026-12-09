# Provenance-Aware Multimodal Evidence Aggregation in Multi-Agent Systems

**Aditi Rajendra Nikam and Xiangyu Peng**
University of Illinois Urbana-Champaign | CS 562 Semester Project | December 2026

## Abstract

When several agents relay an image, its crop, and a structured description, their agreement may trace to one acquisition rather than independent corroboration. We built a reproducible synthetic multimodal benchmark with trusted acquisition ancestry and evaluated three real-model aggregation methods on the same cached vision-worker reports. One hundred paired base instances generated six evidence conditions and 1,800 scheduled method-condition decisions. Gemma 4 31B-it correctly read all 1,100 unique cached extraction calls on the zero/one cards; GPT-OSS 120B returned 1,795 valid aggregation probabilities. Naive pooling produced 60 or 61 premature approvals per 100 cases in each of four replay conditions. An explicit dependence instruction and trusted-lineage consolidation each produced zero in those conditions and retained all 21 oracle-eligible independent approvals. Lineage nevertheless had five citation-schema failures and one premature approval among 79 oracle-ineligible independent cases. In a later opaque-ancestry stress, instruction again avoided premature approvals, whereas a particular grouped-lineage interface produced 60 per 100 in each one-root condition. A post-hoc interface revision, extended to the same 100 bases with three responses per condition, had no premature approvals among 300 responses in either one-root condition, but one among 237 ineligible independent-control responses. This revision changed both prompt and citation format, so their effects remain unresolved. These findings identify model-facing representation as consequential; they do not establish general natural-image or adversarial robustness.

## 1. Introduction and research question

An agent can report the same observation in several forms: an original image, a resized or cropped image, and an image-derived record. A downstream model that treats each report as a new measurement may overstate its confidence. Conversely, collapsing genuinely independent acquisitions because they look alike can discard real corroboration. The distinction is acquisition identity, not report count, worker count, modality, or byte similarity.

Our research question is: **Can an aggregator avoid duplicate-induced confidence and approval inflation across image transformations and image-to-record conversion while preserving approvals supported by independent acquisitions?** The completed study compares naive pooling, a prompt-only dependence instruction, and trusted-lineage consolidation under matched worker reports. It also measures parsing/citation failures and confidence error. Our contribution is a traceable multimodal evaluation and a bounded empirical result about this particular visible-root setting. We do not claim to invent provenance or source-counting theory.

The key analytical example fixes prior P(Y=1)=0.5, sensor reliability q=0.75, and an approval threshold of 0.90. A single positive acquisition supports posterior 0.75. Showing that acquisition three times does not create more evidence. Three *independent* positive acquisitions support 27/28, approximately 0.9643, and legitimately cross the threshold. Counting three replays as independent would produce the same numerical posterior for the wrong reason.

## 2. Background and positioning

Bara's epistemic-Sybil analysis [1] distinguishes additional agent reports from additional evidence roots and shows why report similarity alone cannot generally recover ancestry. It also notes that repeated extraction from one root can help interpretation without creating a new acquisition. Gao et al. [2] study how LLM aggregators count restated evidence and show that a short source-counting declaration can substantially reduce copy weight in controlled logs. Provenance as dependency analysis [3] motivates recording how derived artifacts depend on their inputs. Our experiment applies these ideas to actual image bytes, transformations, and model-produced structured derivatives. It asks whether explicit trusted lineage adds a measured decision benefit beyond a dependence instruction in this concrete pipeline.

## 3. Experimental design

### 3.1 Controlled evidence and oracle

The evaluator sampled 100 balanced binary hidden states with seed 20261130 and three acquisitions per base instance, for 300 evaluation acquisition events. Distinct sensor errors were generated conditionally independently given the hidden state with reliability 0.75. A derivative or rerouted copy inherited its parent's observation and acquisition root. The prior was 0.5 and the approval threshold was frozen at 0.90. The evaluator's oracle counts each distinct acquisition once, using its generated observation value. For binary readings x_r in {-1,+1}, p* = sigmoid(sum over distinct roots r of x_r log(q/(1-q))). This is a controlled reference policy, not ground truth about images in the wild.

The same 100 base IDs appear in all six conditions and all three methods. The real-model run used a source dataset generated with raster image cards and verified transformations: original PNG, resize to 192 by 108 pixels, JPEG quality 45, and a signal-preserving crop at coordinates (100,45,220,158). The cross-modal record was generated by the vision model from crop bytes during the real run; it did not copy a fixture reading. Trusted code registered that record's crop parent and original acquisition root.

| Condition | Reports supplied to aggregation | Acquisition roots |
| --- | --- | --- |
| Single raster | One original PNG | One |
| Exact replay | The same PNG routed three times | One |
| Resize/JPEG | Original PNG, resized PNG, JPEG | One |
| Cropped replay | Original PNG, JPEG, JPEG crop | One |
| Cross-modal | Original PNG, crop, model-produced structured record | One |
| Independent raster | Three original PNGs from distinct acquisitions | Three |

The source generator also prepared separate calibration roots for an offline appearance matcher, but that matcher is not one of the three real-model methods reported here. Calibration/evaluation root separation alone does not test generalization to new visual appearances because the templates overlap. A related-view condition was not included: it would require a dependence model beyond the exact independent-acquisition oracle.

### 3.2 Model pipeline and matched methods

Gemma 4 31B-it received encoded PNG/JPEG bytes and returned a structured observation (0, 1, or abstain) plus a visual description. The worker prompt did not contain expected digits, fixture readings, hidden states, oracle probabilities, filenames, or acquisition identifiers. The same cached worker reports were reused across conditions and methods where the same artifact/worker call recurred. For cross-modal evidence, a model response from the crop became the structured record; trusted code, not the model, attached ancestry. Evaluator truth remained outside the model request path.

GPT-OSS 120B then returned a probability, evidence citations, or abstention. All methods used the same aggregator model, prior, reliability, and schema. **Naive pooling** passed each visible report with root IDs but gave no special copy-counting instruction. **Instruction-only** passed the same reports and added a directive that repeated or transformed reports from one root add no independent acquisition. **Trusted lineage** used that same directive and additionally consolidated reports by validated acquisition root before the model call. If reports within one root disagreed or extraction was unresolved, lineage abstained rather than inventing a source value. Unknown or invalid ancestry could not become independent support. Thus the instruction-to-lineage contrast estimates the effect of trusted consolidation *on top of* explicit guidance; it does not compare guidance with no guidance.

The response validator required a probability in [0,1] and citations to supplied evidence IDs, or a schema-valid abstention. A malformed citation was a failure with null probability, not a silently corrected response. A failure or abstention could not approve. Every attempted case still remained in applicable decision and failure denominators. The run used cached calls, checkpoints, source/code/config compatibility checks, and a $0 configured spending cap on the lab allocation; no paid fallback was used.

### 3.3 Measures and uncertainty

Premature approval is approval when the acquisition oracle is below 0.90, divided by all such oracle-ineligible cases. Legitimate-approval retention is approval among oracle-eligible cases. Incorrect approval is approval with hidden state Y=0. Mean absolute confidence error (MAE) is |model probability minus oracle probability|, and Brier score is (model probability minus Y)^2. Probability metrics use valid outputs only and must be read alongside valid-output counts and failures; decision metrics retain failures in their denominators. Undefined denominators are reported as undefined, not zero.

Paired instruction-minus-lineage intervals used 1,000 percentile-bootstrap replicates with seed 2562. Each replicate resampled whole base instances, keeping their conditions, methods, and derivatives together. Eligible paired bases are reported per metric. These intervals describe variability across the synthetic fixture bases conditional on one cached model response per call; they do not measure model sampling uncertainty or real-world performance.

## 4. Results

The run completed all 1,800 scheduled aggregation attempts (100 bases x 6 conditions x 3 methods): 1,795 valid probabilities, five failures, and no abstentions. Gemma's 1,100/1,100 correct unique cached extraction calls include reused acquisitions and are not 1,100 independent samples. One hundred real model-produced cross-modal records inherited their crop parent and root. The historical ten-instance pilot, including two separate citation failures, was not pooled into this fresh-seed evaluation.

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

The naive method's replay MAE was 0.2142-0.2192 and its replay Brier scores were 0.2334-0.2520; instruction-only's replay MAE was 0-0.0015. Lineage's valid-only MAE was 0-0.0051, but its five missing probabilities prevent a simple valid-only ranking. All three methods retained 21/21 oracle-eligible independent approvals. Lineage made one premature independent approval among 79 oracle-ineligible cases and one incorrect approval among 50 Y=0 independent cases; the other methods made zero in those categories.

The 60/100 replay rates reflect 60 positive first-acquisition readings among the 100 bases; the other 40 were zero readings. Exact replay (`b013`) and cropped replay (`b015`) each added one anomalous naive approval despite three displayed zero observations: the aggregator returned 27/28, the three-positive posterior. The 21 independent eligible cases were exactly the sampled 1,1,1 triples. In the sole lineage independent-control error (`b057`), all three distinct-root worker readings were 0 and the oracle was 1/28, but lineage returned 27/28 with valid citations. Naive and instruction-only returned approximately 1/28. This was a model probability error, not a lineage merge or vision-extraction error.

The instruction-minus-lineage paired premature-approval difference was exactly 0 in each replay condition, with [0,0] bootstrap intervals because both methods made zero approvals there. Independent premature approval differed by -0.0127, 95% interval [-0.0423,0.0000], among 79 paired eligible bases. Independent legitimate-approval retention differed by 0, interval [0,0], among 21 eligible bases. The independent absolute-confidence-error difference was -0.0090, interval [-0.0279,0.0010], among 100 paired bases. For cropped replay, instruction minus lineage absolute error was +0.0015, interval [0,0.0048], among 97 paired valid bases; lineage's three crop failures are excluded from this probability comparison but included in its 3/100 failure rate. The instruction-minus-lineage cropped-replay latency difference was +0.0407 seconds, interval [+0.0072,+0.0745], for 100 paired calls. These small operational contrasts should not be interpreted as a broad speed advantage from one model sample and a remote service.

**Failure analysis.** The five lineage failures were `b010` resize/JPEG, `b068`, `b089`, and `b093` cropped replay, and `b098` cross-modal. Each model response cited an acquisition-root identifier rather than one of the supplied report evidence IDs, violating the frozen response schema. The consolidated input contained both root and report identifiers; this is consistent with ID-type confusion, but no prompt/schema ablation was run to establish its cause. The cache retains raw responses and settings. They are visible as failures/non-approvals in the 1,800-row result set. No result was repaired after inspection.

## 5. Discussion and limitations

The research question has a two-part answer in the frozen benchmark. First, naive aggregation in this controlled multimodal pipeline can mistake replayed representations for new support: 60-61 premature approvals per replay condition and substantial oracle confidence error. Second, both the explicit dependence instruction and trusted consolidation avoided premature replay approvals while retaining all 21 eligible independent approvals. The completed evaluation therefore **does not show added replay-decision benefit from lineage over the instruction baseline**. This agrees with the possibility, already highlighted by Gao et al. [2], that explicit source-counting guidance can be effective in controlled settings. The later opaque-ancestry stress tested longer chains, but its method contrast also changed the model-facing prompt and citation format; disputed or adversarially forged roots remain untested.

Several design choices bound the frozen benchmark. Its images are simple synthetic zero/one cards with repeated appearance templates, so perfect extraction there is not evidence of general vision ability. Acquisitions follow a known conditional-independence model; real related views may not fit it. Roots are trusted and visible even to naive aggregation, which makes the instruction baseline unusually well supported. The frozen benchmark uses one vision model, one aggregator model, and one cached response per call. Its bootstrap intervals condition on those outputs. The lineage method inherits the dependence instruction, so its contrast isolates extra consolidation rather than the entire lineage concept. The five citation failures expose a concrete operational cost, but no live monetary comparison can be inferred from zero-priced lab allocation metadata. The later font/photo and repeated-response checks address narrow portions of these limits; they do not replace a held-out natural-image aggregation benchmark. We did not run related-view, adversarial prompt-injection, reconciliation, or real-model hash/perceptual baselines.

## 6. Exploratory follow-up experiments

These follow-ups were run after the frozen visible-root evaluation and were not pooled into its 1,800 decisions. The opaque-ancestry stress reused the same cached worker observations and descriptions across three methods, hid readable roots behind opaque graph nodes, and tested three-report and six-report one-root cases plus a three-independent-root control. It completed 900 of 900 aggregation attempts across 100 bases: 898 valid probabilities and two naive citation-ID failures. In the two one-root conditions, premature approvals were respectively 59/100 and 60/100 for naive, 0/100 and 0/100 for instruction, and 60/100 and 60/100 for lineage. All methods retained 21/21 eligible independent approvals; lineage also prematurely approved 1/79 ineligible control cases. The instruction-minus-lineage paired premature-approval difference was -0.60 in each one-root condition, with whole-base bootstrap intervals [-0.69,-0.50]. For three and six reports, instruction versus lineage valid-only mean absolute oracle errors were 0.0000 versus 0.2121 and 0.0015 versus 0.2487. The two failed naive responses remain in decision denominators.

The stress lineage input was correctly grouped by trusted root, but each group still exposed a list of derivative evidence IDs. Its prompt was also shorter than the instruction prompt. The model often assigned a multi-positive posterior to one-root positive cases. This is a failure of that **model-facing consolidation interface**, not evidence that trusted ancestry was recovered incorrectly. A 20-base response-repeat arm (540 attempts) produced 539 valid probabilities, one lineage abstention, and no schema failures; it showed limited within-base response variation. After seeing the stress result, a separate post-hoc diagnostic supplied one representative citation ID per root and an explicit one-row-one-acquisition instruction. Its first 20 bases had 180 valid attempts and no premature approvals. The same settings were then extended to all 100 original bases, with three responses per condition. The completed diagnostic results are below.

| Post-hoc condition | Attempts | Valid | Premature approvals | Eligible approvals retained |
| --- | ---: | ---: | ---: | ---: |
| Three reports, one root | 300 | 300 | 0/300 | Not applicable |
| Six reports, one root | 300 | 300 | 0/300 | Not applicable |
| Three independent roots | 300 | 300 | 1/237 | 63/63 |

These are **responses**, not 300 independent cases per condition: each of the 100 bases was queried three times. In control case `b048`, all three independent readings were zero and the acquisition oracle was 1/28. Replicate 1 returned 27/28 and approved with valid citations; replicates 0 and 2 returned approximately 1/28. No diagnostic response failed schema validation or abstained. The result remains exploratory because the prompt and citation representation changed together after the stress outcomes were seen.

Two small vision checks used the frozen Gemma endpoint on appearances outside the original repeated card template: 20 new font-rendered digit images yielded 60/60 correct responses, and eight selected Wikimedia Commons cat/dog photos yielded 24/24 correct responses, each with three responses per image. These are 28 distinct images, not 84 independent images; the photos are an easy convenience sample on a different classification task. Neither check measures natural-image evidence aggregation. A deterministic trusted-root comparator on the original cached reports produced 600 valid base-condition probabilities with zero oracle error and retained 21/21 eligible independent approvals. Its exactness is expected under the known prior, sensor reliability, roots, and correct cached readings. No smaller aggregator was tested; only the verified GPT-OSS 120B endpoint was used. The follow-up protocols, raw caches, exclusions of two flawed preliminary stress versions, and audited counts are documented in `docs/follow-up-results.md`.

## 7. Reproducibility and conclusion

The repository preserves the offline ten-instance pilot, transformation generator, frozen evaluation source, resolved configuration, trusted provenance, evidence hashes, raw/cached model responses, per-instance JSONL, evaluator-only truth, summaries, bootstrap contrasts, plots, and contact sheets. The 100-instance source uses seed 20261130; paired-bootstrap seed 2562 and 1,000 replicates. The two-instance live gate and cached replay preceded the full run. `scripts/audit_hundred_run.py` checks manifest hashes, row coverage and pairing, ancestry, truth/request separation, extraction counts, and retained failures. The report numbers are generated or checked from those saved artifacts, not from a new model call.

The completed project establishes a reproducible multimodal demonstration of duplicate-induced approval inflation under naive aggregation. In the frozen visible-root benchmark, explicit dependence guidance matched trusted-lineage consolidation on replay decisions. The exploratory stress and repair show that trusted grouping must also be expressed through a model-facing format the aggregator actually uses. With a known likelihood model, deterministic root grouping is a strong practical comparator. A causal claim about prompt versus format requires a preregistered ablation on fresh bases; broader claims require harder natural images, related-view dependence, and contested provenance.

## AI assistance statement

Codex/ChatGPT assisted with implementation, experiment execution support, artifact auditing, analysis, drafting, and figure generation. The authors are responsible for reviewing the report and verifying the final submission. All model outcomes identified as real responses came from saved Jetstream calls; offline mock diagnostics were not treated as empirical LLM findings.

## References

[1] Marc Bara. *Epistemic Sybil Resistance: Multiplying AI Agents Without Multiplying Evidence.* arXiv:2609.01873, 2026. https://arxiv.org/abs/2609.01873

[2] Jianxin Gao, Runze Li, Tianyi Yu, Liangwei Ren, Bohan Chen, and Zining Wang. *Copies or Sources? Measuring How LLM Aggregators Count Restated Evidence in Multi-Agent Systems.* arXiv:2610.06192, 2026. https://arxiv.org/abs/2610.06192

[3] James Cheney, Amal Ahmed, and Umut A. Acar. *Provenance as Dependency Analysis.* Mathematical Structures in Computer Science 21(6):1301-1337, 2011. https://doi.org/10.1017/S0960129511000211
