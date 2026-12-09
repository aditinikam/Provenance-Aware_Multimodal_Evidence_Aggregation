# Poster reviewer questions: answers grounded in the saved run

Checked against `artifacts/evaluation-100-real/results.jsonl`,
`worker_reports.jsonl`, the cached parsed responses, and the frozen protocol.
Use these as conversational answers; the case IDs are available if a reviewer
asks to see the audit trail. These are interpretations of this experiment, not
new experiments.

## Why did instruction match lineage?

Both methods saw trusted root IDs. Instruction-only received every report plus
an explicit directive to count one acquisition once. Lineage received that
same directive *and* trusted preprocessing that consolidated reports by root.
On these short, visible-root, two-glyph cases, the model could usually perform
the grouping from the prompt. The result measures no added replay-decision
benefit from preprocessing *on top of* the instruction. It does not show that
provenance is generally unnecessary.

## Why use lineage if instruction did better operationally here?

For this exact controlled task, instruction had zero replay premature approvals
and no schema failures, while lineage had five citation failures and one
independent-control premature approval. We should say that plainly. Trusted
lineage still supplies a machine-checkable dependency record and a way to
consolidate before prompting. Whether it helps when roots are less visible,
contexts are longer, transformations are deeper, or sources are contested is
**untested**, not a result we can claim. It also had a real operational cost in
this run: the five invalid citations.

## Why ask an LLM to aggregate probabilities?

The research target was *LLM aggregation behavior* under different evidence
handling. In the simple known-reliability world, a deterministic program can
deduplicate by trusted root and apply Bayes exactly; that is what the evaluator
oracle does. A deployed system with known likelihoods and trusted event IDs
should prefer that deterministic calculation. The vision model is useful here
to test actual pixel extraction and image-to-record conversion, and the text
model lets us measure whether an agent aggregator follows dependence guidance.
The experiment does not establish that an LLM is the best production calculator.

## Why 60 or 61 naive approvals rather than 100?

The first acquisition read **1 on 60 bases** and **0 on 40 bases**. Replaying a
positive reading typically pushed naive aggregation over the 0.90 approval
threshold; replaying a zero generally did not. The 60 positive readings
comprised 42 cases with Y=1 and 18 with Y=0; the 40
zeros comprised 32 with Y=0 and 8 with Y=1. Exact replay and cropped replay
each had one additional approved zero-reading case: `b013` and `b015`,
respectively. In both, all displayed worker observations were 0 but GPT-OSS
returned 27/28, the three-positive posterior. Therefore 61/100 includes one
model calculation/sign error, not one additional positive source. The 60/100
rates in resize/JPEG and cross-modal match the 60 positive first acquisitions.

## What are all six conditions?

One original PNG (**single raster**); one PNG sent to three workers (**exact
replay**); original, resized PNG, and JPEG (**resize/JPEG**); original, JPEG,
and crop (**cropped replay**); original, crop, and model-generated structured
record (**cross-modal**); and three distinct acquisitions (**independent
raster**). The chart emphasizes the four replay conditions. Single raster is
the sixth condition and the one-report baseline.

## Why only 21 eligible independent approvals?

The 100 base hidden states were balanced 50/50, but sensor observations were
sampled with reliability 0.75. With three independent readings and threshold
0.90, only a **1,1,1** triple has oracle posterior above threshold. Exactly
21 sampled bases had that triple (all with hidden state 1 in this seed). The
other 79 were oracle-ineligible. All three methods approved all 21 eligible
cases; lineage alone approved one of the 79 ineligible cases.

## Where do 0.75 and 27/28 come from?

Prior odds are 1 because P(Y=1)=0.5. A positive reading has likelihood ratio
q/(1-q)=0.75/0.25=3. One independent positive makes odds 3:1, hence
posterior 3/4=0.75. Three independent positives make odds 3^3=27:1, hence
27/28=0.9642857. Three replays of *one* positive still contribute only one
likelihood factor, leaving 0.75.

## Did caching hide worker/model variance?

Yes. Caching paired the three methods on identical worker reports and prevented
extra calls on resume, which makes the handling comparison cleaner. It also
means the 1,100/1,100 extraction result is one cached response per logical
call on very simple cards, not repeated-sample accuracy or natural-image
performance. The bootstrap resamples base instances; it does not capture
variation from rerunning either model. A repeat-sampling study is needed.

## What caused five citation failures?

The immediate, verified failure is ID type: `b010`, `b068`, `b089`, `b093`,
and `b098` lineage responses cited an acquisition root such as `b010-a0`
instead of a supplied report evidence ID such as `b010-a0-png`. The schema
rejected them, leaving null probabilities. The consolidated prompt includes
both `root_ids` and `evidence_ids`; choosing between them may have confused
the model. That is a plausible explanation, **not a proven root cause**. A
prompt/schema ablation would be needed to separate formatting from model
reasoning. We did not repair or remove the failures.

## What happened in the 1/79 lineage control error?

For `b057` independent raster, all three worker observations were **0** from
three distinct roots. The oracle posterior was **1/28 = 0.0357143**. Naive
returned 0.036 and instruction-only returned 0.0357142857, both non-approvals.
Lineage returned **27/28 = 0.9642857** with valid citations and approved. This
is a model aggregation/sign error on three negative readings, not a provenance
merge or extraction error. It was also an incorrect approval because Y=0.

## How would provenance become trusted in a real system?

Instrument acquisition at ingestion and assign event IDs in a system-controlled
registry. Require every transformation and routing step to record parents and
inherit roots outside worker-authored text. If an external or unlogged artifact
arrives, mark ancestry unknown; do not let it count as fresh independent
support. Signed attestations could protect a recorded chain, but signing alone
does not prove that two physical observations were independent. We did not
implement signing or test malicious metadata.

## What about near-identical independent images?

Appearance alone cannot always decide acquisition identity: the same bytes can
come from separate events, and different bytes can descend from one event. The
offline controls demonstrate that hash and perceptual matching can merge
byte-identical independent acquisitions, while trusted lineage keeps the events
distinct. Without trustworthy acquisition metadata, exact recovery is not
guaranteed; content matching is a heuristic with explicit error rates.

## Would a smaller model change the result?

Possibly, but there is no measurement here. We used one vision model, one
120B aggregator, fixed prompts, and one cached response per call. A smaller
model might fail to follow the visible-root instruction more often, or lineage
preprocessing might help it. The reverse could also happen. A smaller-model
comparison remains unrun; the later follow-up repeated GPT-OSS responses only.

## Did later experiments change the poster's claim?

The printed poster reports the frozen visible-root 100-base evaluation. Later,
separately labeled exploratory work tested opaque ancestry on the same cached
synthetic worker reports. With three or six dependent reports, instruction
made no premature approvals on 100 bases, while a lineage-facing format that
listed all derivative citation IDs made 60 in each condition despite correct
trusted grouping. A post-hoc format with one visible citation ID per root
made none on 20 bases with three responses each. This points to a
model-interface problem: correct ancestry in trusted code is insufficient if
the LLM-facing representation invites source counting. The repair changed
prompt and format together, so it does not isolate the cause. See
`docs/follow-up-results.md`. We also repeated GPT-OSS responses and tested
new font glyphs and eight selected natural photos; no smaller model was run.
