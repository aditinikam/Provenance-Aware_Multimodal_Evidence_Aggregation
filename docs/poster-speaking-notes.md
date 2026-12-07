# CS 562 poster speaking notes

Poster: `output/pdf/cs562-poster-34x44.pdf` (landscape ANSI E, 44 x 34 inches).
Authors: Aditi Rajendra Nikam and Xiangyu Peng.
For case-level reviewer answers, see `docs/poster-reviewer-qa.md`.

## Opening, about 90 seconds

"Our question is whether a team of AI workers can mistake repeated versions of
one observation for independent confirmation. Imagine a sensor image, its crop,
and a structured record produced from that crop. They look like three reports,
but they all descend from one acquisition. If we count them three times, a single
positive reading can look much stronger than it is. In our simple oracle, one
positive source means probability 0.75; three independent positives mean 27/28.

We built 100 paired synthetic sensor cases. A vision model read the image bytes,
including transformed cards, and produced structured records. The same cached
worker reports went to a text model under three methods: naive pooling, an
instruction to account for shared roots, and trusted-lineage consolidation.

In each of four replay conditions, naive pooling made 60 or 61 premature
approvals out of 100. Instruction-only and lineage made zero in all four. This
means lineage did not add a decision benefit over explicit instructions in this
setting. All three methods retained 21 of 21 eligible approvals when the three
observations really were independent. We kept five lineage citation failures
visible in the results; the model cited acquisition roots instead of the report
IDs it was asked to cite.

The result is deliberately bounded. These are synthetic zero/one cards with
repeated appearance templates and trusted, visible roots. We have not shown
that the same behavior holds for natural images, hidden or forged provenance, or
adversarial text."

## 20-second version

"Three workers can pass around one image and its derivatives, creating apparent
agreement without new evidence. In 100 paired synthetic cases, naive aggregation
made 60-61 premature approvals per replay condition. Both an explicit dependence
instruction and trusted lineage reduced those to zero. Lineage gave no added
decision benefit here and had five citation failures, so our claim is about this
controlled setting, not general model safety."

## Questions you may get

**What is the contribution if instructions work just as well?** A matched
real-model comparison with shared cached reports, actual image extraction, and
trusted derivative ancestry. It identifies a condition where a lightweight
instruction suffices, while exposing five operational lineage failures. The
formal ancestry record remains useful for traceability, but we did not measure
an extra decision gain from it on replay cases.

**Why not count identical images by hash?** Appearance and acquisition are
different concepts. Independent acquisitions can have identical bytes; resizing,
cropping, and captioning change bytes without creating a new acquisition. The
lineage registry tracks the acquisition event across those transformations.

**What does 'premature approval' mean?** The method approved at the fixed 0.90
threshold even though the acquisition-based oracle did not. Each replay
condition has 100 such oracle-ineligible cases. A failed or invalid model output
cannot approve and remains in the denominator.

**Were the images actually read by a model?** Yes, Gemma received encoded image
bytes and returned structured observations. The saved 100-instance run had
1,100/1,100 correct unique cached extraction calls on the synthetic cards.
Those calls reuse base acquisitions; they are not 1,100 independent images or
evidence of natural-image accuracy. Earlier offline mock diagnostics are separate.

**Did lineage ever hurt?** Five of 600 lineage aggregation attempts failed
citation validation: one resize/JPEG, three crop, and one cross-modal. In the
independent condition lineage also made one premature approval among 79
oracle-ineligible cases; instruction and naive made none. We keep both findings
in the analysis.

**What do the confidence intervals mean?** We resampled whole base instances,
keeping all conditions and methods together. The intervals describe variability
among these synthetic fixtures with one cached response per call. They do not
measure variation from rerunning the models or generalize to real photographs.

**What follow-up have you run?** After freezing this poster, we checked 20
new font-rendered glyphs and eight selected natural cat/dog photos, with three
vision responses each; all responses matched the evaluator labels on these
small, easy sets. We also ran an opaque-ancestry aggregation stress test on
cached synthetic worker reports. Its instruction arm avoided premature
one-root approvals, while its first lineage-facing format often counted
derivative citation IDs as extra support. A separately labeled post-hoc
one-citation-per-root interface avoided that error on 20 bases. These are
exploratory follow-ups, not numbers pooled into the printed poster.

**What remains?** A fresh, preregistered prompt-versus-format ablation would
separate those two interface changes. Related views need an explicit dependence
model, and forged or missing lineage needs an adversarial provenance test. A
larger natural-image aggregation study and other model sizes remain untested.

## Before presenting

Submit the poster PDF through the CS department's poster-print request. The
course email requires at least 48 hours before the December 9, 12:30 PM session;
submitting by December 5 or 6 leaves a safer buffer. The departmental service
accepts ANSI E (34 x 44 inches), and the PDF is set to exactly that size. Select
34 x 44 inches on the form. Pick up after the Engineering IT notification at
Siebel 2302. Arrive at the second-floor atrium around 12:15 PM for setup and
check the assigned TA time slot.
