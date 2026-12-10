# Project memory

Updated December 9, 2026 (America/Chicago). Branch: `add-latex-final-report`.

## Persistent instructions

Read this file at each task. Update it after changes with actual verification,
limitations, and next steps. Use lowercase task-named branches, never `codex/`.
Preserve uncommitted work; no implicit commit/push/publication. Maintain default
offline execution without credentials, paid services, GPU, or model downloads.
Truth/oracle values must stay outside worker/model inputs. Unknown ancestry and
unresolved conflicting root interpretations must not become independent support.
Mock diagnostics are never empirical LLM findings.

## Current status

The original 100-base real-model benchmark remains frozen. The poster and final
report include separately labeled exploratory follow-up findings. New
exploratory follow-ups on `run-follow-up-experiments` are complete: a 100-base
opaque-ancestry aggregation main arm, a 20-base three-response repeat arm,
20 held-out font images, eight attributed natural photos, a deterministic
trusted-root comparator, and a post-hoc canonical-lineage interface
diagnostic now extended to all 100 bases with three responses per condition.
The full findings and denominators are in `docs/follow-up-results.md`.
The extended diagnostic has 900/900 valid responses, no one-root premature
approvals in either 300-response condition, and one premature approval in
237 ineligible independent-control responses. Next scientific
step: preregister a prompt-versus-format ablation on fresh bases if the
interface mechanism needs causal separation. The original benchmark numbers
remain unchanged in the updated poster and report.

## Canonical-lineage extension — December 9

Created task branch `extend-canonical-lineage-diagnostic` from a clean
`run-follow-up-experiments` checkout. Resumed the saved 20-base diagnostic on
the authenticated lab VM to 100 bases x three conditions x three responses,
with unchanged runner hash, prompt, model, configuration, seed, and source.
Copied complete request/response cache and results to
`artifacts/canonical-lineage-20261206-complete`. Full cache-only replay passed
(900 rows, 900 valid, zero failures). Local analysis verified 100-base coverage,
all condition/replicate rows, matching worker-call ancestry, one visible citation
ID per root, and absence of evaluator fields in requests. Results: zero of 300
premature approvals in each one-root condition; 63/63 eligible independent
approvals retained; one of 237 ineligible independent responses prematurely
approved (`b048`, replicate 1), while its other two responses did not. Updated
analysis, documentation, and report; the poster's 20-base statement remains
a true historical subset. Focused canonical-lineage tests and the full 49-test
suite passed. Limitations: same inspected source bases, post-hoc prompt and
format change together, 300 responses per condition cluster within 100 bases,
and one independent-control probability error. Next: a fresh frozen 2 x 2
prompt/format ablation if causal attribution is needed. No commit/push yet.

## Final-report clarification — December 9

Updated the abstract and added a compact post-hoc results table for the full
100-base extension: 900 valid responses; zero of 300 premature approvals in
each one-root condition; 63/63 eligible independent approvals retained; one
of 237 ineligible independent responses prematurely approved. The report
names the `b048` response error, explains that three responses per base are
dependent, and retains the post-hoc prompt/format confound. The PDF builder
now checks the table against saved `analysis.json`. Rebuilt the six-page PDF;
confirmed the new table and error text by extraction and visually inspected
pages 1, 5, and 6 for layout. No model calls were made. Next: author review
before submission; do not treat this extension as a held-out causal ablation.

## LaTeX report — December 9

Created task branch `add-latex-final-report`, preserving the uncommitted
diagnostic extension. Added `scripts/build_final_report_tex.py` to generate
`docs/final-report.tex` from the current Markdown report, including the
frozen results, post-hoc 100-base table, limitations, references, and an
editable native bar/table figure. Compiled with Tectonic to
`output/pdf/final-report.pdf`. The first compile downloaded standard TeX
bundle/font files; the final `tectonic -C` compile succeeded offline without
warnings. Extracted and checked key counts (1,795 valid original outputs,
900 diagnostic responses, 1/237 control error, 63/63 retention, `b048`).
Rendered all seven pages and visually inspected the page contact sheet;
no clipping or overlapping content observed. This is an alternate PDF, not
byte-identical to the ReportLab PDF. Next: authors review the LaTeX source
and choose which PDF to submit. No model calls, commit, or push.

## Overleaf compatibility — December 9

The user showed Overleaf's default pdfLaTeX compile failing because the
generated source loaded `fontspec`, which requires XeLaTeX/LuaLaTeX. Replaced
that dependency with `fontenc` and `inputenc` in the open
`docs/final-report.tex` and its generator. The built-in LaTeX editor compiler
reported success on the saved file. No content or result numbers changed.
Next: if using a separate Overleaf copy, replace its preamble or upload the
updated source; regenerate from Markdown with the updated script as needed.

## Final-report rubric formatting — December 9

Reworked `docs/final-report.md`, its generator, and the open
`docs/final-report.tex` for the supplied final-report requirements. The LaTeX
source uses 12-point type, default single spacing, and 1-inch margins;
sections now follow Abstract, Introduction, Related Work, Methodology,
Results & Analysis, Discussion, Conclusion & Future Work, and References.
Added the team repository URL in the conclusion. Condensed repetition while
retaining method details, failures, denominators, the 100-base post-hoc result,
and its confound. Verified the existing saved-result report checks pass.
The built-in editor compiler succeeded. A temporary page-counter assertion
confirmed references start on page 7, meaning six body pages; the assertion
was removed and the final source compiled again successfully. The editor's
PDF preview is current; `output/pdf/final-report.pdf` is an older export and
must be rebuilt before submission. Next: author proofread and verify the
exported PDF in Overleaf, whose pdfLaTeX pagination may differ slightly.

## Prior-style typography and full-page use — December 9

Used the user-pasted prior report only as a style reference, preserving the
current empirical findings. Updated the LaTeX generator and open `.tex` file
to `mathptmx` Times-style text, 12-point font, 1-inch margins, a compact
centered title, 2-point paragraph spacing, no indent, and the prior compact
heading spacing. Added substantive explanation of trusted provenance,
paired controls, replay-rate interpretation, the post-hoc confound, and
deployment implications to use the full six-page body. The built-in editor
compiler succeeded. A temporary page-number assertion after `\clearpage`
confirmed references start on page 7; the assertion was removed and final
source compiled again. Saved-result validation passed; no model calls.
The existing exported PDF is still from an earlier layout and must be
re-exported from the open editor or Overleaf before submission.

## Related work and table review — December 9

Expanded Related Work from one paragraph to three, adding the W3C PROV-DM
recommendation and C2PA technical specification as context. The report
distinguishes derivation/authenticity records from statistical independence and
does not claim the prototype implements C2PA signing. Moved the team GitHub
link into the Introduction. Replaced the three-column conditions `longtable`
with a single `tabularx` table to prevent a repeated-header extraction/layout
artifact; the source maps Independent raster to Three acquisition roots.
The built-in editor compiler succeeded. A temporary page assertion confirmed
references still start on page 7 (six body pages), then was removed before
final successful compilation. Next: author review of the editor preview and
Overleaf export. No model calls or experiment changes.

## Poster and report update — December 6

Added the saved opaque-ancestry main result, the separately labeled post-hoc
20-base interface repair, and the held-out vision checks to the poster and
integrated report. The report also covers the repeat arm and deterministic
comparator; it keeps all follow-up attempts separate from the original 1,800.
Rebuilt both PDFs from local artifacts without model calls. Verification:
`scripts/audit_followup_results.py` passed (900 main, 540 repeat, 180 repair,
84 vision responses); 49 unit tests passed; report builder's frozen-result
checks passed; the six-page report PDF contains the follow-up section and
counts; the 44 x 34 inch poster rendered and was visually inspected after
adjusting a panel overlap; `git diff --check` passed. The exploratory stress
still confounds prompt wording with citation representation, the repair is
post-hoc and small, and the natural-photo sample is easy and limited. Next:
authors should review wording and print proof; preregister a fresh prompt x
format ablation before making a causal mechanism claim. No commit/push.

## Historical Jetstream pilot status — November 8

UIUC CS 562: provenance-aware multimodal evidence aggregation. Distinguish extra
representations of one acquisition from genuinely independent acquisitions.

The user authorized real vision extraction, actual model-produced cross-modal
records, LLM aggregation with matched cached workers, failure/cost logging, and
preliminary results for the PDF. Initial constraints were free-tier Gemini, exact $0 cap, no paid fallback, first
two then ten. The latest user request changes the models to lab-hosted Gemma
vision and GPT-OSS text aggregation, after a two-card image capability check. User confirmed free-tier project with billing disabled; key
is saved outside the repository. Never display it or put it in Git.

**Jetstream ten-instance live pilot is complete.** Gemma correctly read both0/1
capability cards, then110/110 extraction calls. GPT-OSS produced178/180 valid
aggregation outputs; two invalid citations remain failures. Initial two-instance
results are unchanged in the full run. All saved files reproduced byte-for-byte
through local replay with no network.34 tests pass. The earlier Gemini timeout/
503 attempt remains a separate historical run. No100-instance run occurred.

Naive prematurely approved4/10 cases in each of four replay conditions;
instruction-only and trusted lineage each approved0/10. All three retained2/2
eligible independent approvals. Instruction already eliminates replay inflation:
no incremental decision benefit from lineage is established in this pilot.
Lineage also has two citation failures and one resize/JPEG probability error.
These are actual model responses on synthetic cards, not general efficacy claims.

## Implementation notes from November 8

- Original dependency-free offline pilot: ten balanced seeded instances, prior .5,
  sensor reliability .75, three workers, approval gate .90. Three conditions and
  naive/hash/lineage policies; truth separated, exact rational evaluator oracle.
- Reviewed transformations: six paired conditions, four policies, 240 evaluations.
  PNG, 192x108 resize, JPEG quality45, crop [100,45,220,158], explicitly synthetic
  image-to-record fixture copy. Offline workers do not perceive pixels.
- Every derivative inherits parent roots. Hashing uses actual bytes. Perceptual
  baseline uses16x16 RGB distance, threshold .006352124183006534 calibrated on12
  disjoint roots (seed1562). Appearance templates overlap evaluation; no claim of
  new-appearance generalization or image/JSON semantic matching.
- Unknown ancestry/conflicts abstain. Summary decision denominators retain
  failures/abstentions; oracle means include all cases. Missing partitions yield
  undefined matching errors. Review: `docs/review-offline-transformations.md`.
- Separate opt-in `provenance_pilot/vision/` accepts actual image bytes, no fixture
  reading. Gemini-produced structured records inherit crop parent/root in trusted
  code. Three methods: naive LLM, instruction LLM, trusted-lineage preprocessing
  plus same LLM; cached worker content is paired across methods. All methods see
  root metadata; naive is not forced to count sources or ignore ancestry.
- `gemini-3.8-flash` image and structured-output support/free pricing verified in
  official Google docs October30; authenticated model lookup also succeeded.
  Google's OpenAI-compatible endpoint, low reasoning, max2048 completion tokens,
  provider-default sampling, minimum7s request spacing. No OpenAI service calls.
- Cache stores request/raw response, returned model, usage, latency and free-tier
  cost estimate. The $0 guarantee relies on user-confirmed billing-disabled
  account; no provider billing inspection API was used. No retries/fallback.
  HTTP/quota errors persist a stop latch. Interrupted unknown calls are not resent.
- Source/config/evidence changes reject resume. Atomic checksummed result
  checkpoints, request/response cache, process lock, prefix expansion, paired
  whole-base bootstrap, summaries, plots and contact sheets are implemented.
  Final audit fixed stopped replay losing previously attempted failure rows.
- Prior unfinished offline100 work remains: count parameterization, paginated
  contact sheets, `analysis.py`, `checkpoint.py`, benchmark configs. Odd counts use
  balanced pairs plus one seeded random class. No `benchmark.py` runner or full
  100-instance acceptance verification exists; do not claim this milestone done.

## Historical Gemini attempt (October 30)

`artifacts/real-vision-two-stage`: sandbox network failure, no aggregation attempts.
`artifacts/real-vision-gemini`: planned two original dataset bases b000/b001,36
method-condition rows. First vision request timed out after90s. Read-only model
lookup succeeded; a documented manual review cleared only that transport latch,
preserving the cached failed call without resending it. Next aggregator response
failed citation schema (empty citations with non-null probability); next returned
HTTP503 high demand. Stopped immediately. No quota response and no paid fallback.

Three generation requests: one unknown timeout, one received but invalid aggregator
output, one503. Two attempted aggregation failures;34 not-attempted scheduled rows;
0 valid probabilities,0 resolved extractions,0 completed base comparisons. These
rows are operational failures, not evidence of defense effectiveness. No ten-run.

Historical live code hashes are saved in `code_revision.json`; subsequent resume
fixes changed source hashes, so execution under current code correctly rejects
that historical run. Preserve it; a later service-available run needs an explicit
new replicate or reviewed migration, not silent cache relabeling.

## Historical October 30 verification

- Final `.venv/bin/python -m unittest discover -s tests -v`: **30 tests passed**
  (23 existing +7 vision tests using fake transports only).
- New tests: free-only configuration/429 latch; strict schemas/conflict abstention;
  matched reports/prefix extension/offline replay; interrupted call retention and
  cache tamper rejection; evaluator-label intervention leaves requests unchanged;
  stopped-run denominators; stopped replay preserves attempted failures.
- `python3 -m provenance_pilot` runs; tracked pilot artifacts unchanged.
- Transformation CLI to `/tmp/provenance-transforms-20261030` runs240 evaluations.
  Its manifest and existing transformation manifest verify.
- Audited live25-entry manifest, all36 result statuses, and request allowlist.
  Confirmed credential bytes absent from both saved attempt trees and fixture/
  evaluator keys absent from logged model requests. No secret contents printed.
- Viewed transformation contact sheet: transformed glyphs readable. Existing and
  regenerated signal checks pass through tests/CLI (192 including calibration).
- PDF11 pages: original9 page texts preserved, two appended pages rendered and
  visually inspected; no clipping/overlap. Source PDF unchanged. `git diff --check`
  passes. No commit/push.

## Files and commands

- `docs/real-vision-pilot.md`: frozen design, limitations, execution/resume commands.
- `configs/real-vision.example.json`: free-only, user-confirmed account configuration.
- `artifacts/real-vision-gemini/`: preserved failed live attempt, not successful pilot.
- `output/pdf/562-with-preliminary-status.pdf`: original report plus dated addendum.
- `scripts/build_preliminary_report.py`: rebuild addendum from saved outputs.

```sh
python3 -m provenance_pilot
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m provenance_pilot.transformations --output NEW_EMPTY_DIRECTORY
.venv/bin/python scripts/build_preliminary_report.py
# After service recovery and review; NEW output, first two, no paid fallback:
.venv/bin/python -m provenance_pilot.vision.run --instances 2 --output artifacts/real-vision-next
# Only after successful two-instance review: same directory with --instances 10.
```

System Python lacks Pillow. Ignored `.venv` uses existing bundled Python3.12.14
and Pillow12.3.0; no model or dependency downloads were required. PDF uses bundled
ReportLab/pypdf/Poppler. `tmp/` contains ignored PDF previews/font cache.

## Earlier limits and next steps (superseded by Jetstream below)

Gemini service availability blocked empirical results. Review/resume operationally before
any ten-instance live run. No actual cross-modal model record was successfully
produced in this failed attempt, though injected-transport tests exercise the
implementation. Do not substitute the offline fixture record in a live condition.

Only two synthetic glyphs, shared layouts, trusted ancestry and stipulated
conditional independence; no adversarial prompts or reconciliation model.
Citations do not expose LLM internal grouping, so naive/instruction matching
errors are undefined. Intervals describe synthetic-base variability conditional
on cached responses, not model-sampling uncertainty or broad defense performance.
Do not tune on these cases and call them held-out evidence. After a successful
small pilot, revisit the unfinished100-instance offline benchmark separately.

## Current task: Jetstream candidate check — November 8, 2026

Branch `try-jetstream-vision` (started from clean prior branch). User requests Gemma
image extraction and gpt-oss-120b aggregation, conditioned on two successful image
probes. Official Jetstream docs list `gemma-4-31b-it` (including `-it`) at
`https://llm.jetstream-cloud.org/gemma-4-31b-it/v1/`; GPT endpoint/model match the
user's lab command. Docs state community inference is free and consumes no SUs;
user-specific lab eligibility not independently audited. Direct access is limited
to Jetstream/IU networks; external access needs proxy authentication or VM tunnel.

This Mac's direct model-list request returned401. VM `exouser@149.165.175.89` is
reachable but default noninteractive SSH authentication was rejected. User was
asked to open an authenticated SSH control connection in their own Terminal;
no passwords/private key contents requested or read. No image inference yet.

Prepared `scripts/jetstream_image_probe.py`: standard-library-only portable probe,
two separate PNG requests using the user's exact prompt, evaluator-only expected
labels/filenames, raw response and hash logs, strict0/1 completion validation,
no retry/fallback, stop on HTTP/transport failure. Full batch remains gated by
successful image check and working lab access. Focused tests pending execution.

The user authenticated an SSH control connection. Two live Gemma requests from the
VM passed (0 and1), using `gemma-4-31b-it` and exact requested prompt. No key needed
on the authorized VM network. Local two probe tests pass. Added separate worker/
aggregator endpoint support for this exact Jetstream pair, preserving Gemini and
$0/no-fallback guards; no Gemini credentials are read by Jetstream transport.
Provider-specific result labels now identify both model roles. Two-instance
structured pilot and regression verification are next; no claim of batch success.

Jetstream two-instance pilot completed:22/22 extraction calls correct;35/36 valid
aggregations, one hallucinated citation rejected (`b000-a0-ppng` instead of a known
evidence ID). Manifest and identical worker-call pairing verified. The failure
is retained with unchanged prompts/settings. Proceeding to the authorized ten
instances using the same frozen code/config and cached first two. Records for the
two stage are preserved locally in `artifacts/jetstream-two-instance`. Added
Jetstream role-routing/no-credential-fallback tests; all four Jetstream-focused
tests pass. Documentation records corrected URLs, protocol and development-data
limitations; full run and final verification pending.

Prepared a report builder for the new Jetstream results; it requires a completed
ten-instance run and reads actual saved metrics/paired intervals. No final PDF
created yet; final numbers and rendering checks await completion.

## Final Jetstream verification — November 8

- Completed exactly10 base instances, six conditions, three methods:180 attempted
  evaluations,178 valid probabilities,2 citation-schema failures,0 abstentions.
  Both failures are lineage: b000/exact replay hallucinated `b000-a0-ppng`;
  b004/resize-JPEG cited acquisition root `b004-a0` rather than a provided report.
  Failures remain in all eligible decision denominators; probability means expose
  their reduced coverage. No failure was replaced by a fixture/oracle value.
-110 unique image extraction calls correct, including10 actual model-generated
  structured derivatives with preserved crop parents/acquisition roots.290 total
  model calls, usage reported for all:144,649 tokens; summed request latency
  227.51 seconds (not total wall time). No paid fallback or local model download.
- All34 tests pass (30 prior +4 Jetstream tests). Original pilot CLI ran; tracked
  outputs unchanged. `git diff --check` passed. Previous transformation tests run
  as part of full suite and preserve the offline command's behavior.
- `scripts/audit_jetstream_run.py` verifies saved manifest, actual-byte hashes,
  model probability identity, model-record ancestry, truth/request separation,
  shared worker calls/payloads across methods, unique180 rows, and unchanged
  first36 rows from the two-instance snapshot.
- Local `--replay-only` reproduced every saved manifest hash exactly; no network.
  Verified deployed source digest equals local source and recorded deployment
  snapshot. `artifacts/jetstream-deployment.json` records local Git revision,
  branch/dirty state/source hashes; remote execution itself has no Git checkout.
- Two-page results addendum appended to original9-page PDF. Both new pages were
  rendered with Poppler and visually checked. Report distinguishes available-case
  error/Brier means, decision denominators, paired n, and exploratory intervals.
  Original source PDF unchanged. No commit or push performed.

Deliverables:
- `artifacts/jetstream-capability/`: actual2/2 image capability probe.
- `artifacts/jetstream-two-instance/`: initial36-row snapshot,35 valid outputs.
- `artifacts/jetstream-pilot/`: completed180-row run, raw responses/requests,
  summaries CSV/JSON, paired differences, plots, contact sheets, provenance,
  extraction scoring, source hashes, manifest and cache.
- `configs/jetstream-vision.json`, `docs/jetstream-pilot.md`: frozen configuration,
  endpoint/access details and exact run/resume commands.
- `output/pdf/562-with-jetstream-preliminary-results.pdf`: current11-page report.
- `scripts/build_jetstream_report.py`: reproduce dated addendum from saved results.

The remote files are retained under `~/cs562-gemma-probe-20261108` and
`~/cs562-jetstream-pilot-20261108` on the user's lab VM. The user authenticated the
SSH control socket themselves; no password or private-key material was read.

Next: review these exploratory results and failure cases before a larger study.
Do not tune prompts on these ten and present them as held-out validation. No
100-instance real-model run is authorized/completed in this task; the earlier
100-instance offline runner remains unfinished. Important limits: synthetic
seven-segment glyphs, shared appearances and probe/evaluation reuse, trusted roots,
only10 base clusters, two eligible independent approvals, one cached model sample
per call. The instruction baseline already performs well, so a claim of lineage
superiority is not supported. Future study needs held-out appearances/dependence
conditions and a predeclared evaluation, not post-hoc removal of citation failures.

## November 30 task: prepare 100-instance benchmark

Branch `prepare-hundred-instance-benchmark` from clean `try-jetstream-vision`.
Saved pilot audit passed:10 bases,180 rows,290 cached calls,178 valid outputs,
2 retained citation failures,110 correct extraction calls. Full suite:34 passed
before changes. Fresh source seed20261130, calibration seed20261131 generated
at `artifacts/evaluation-100-source`:100 bases,600 paired conditions,300
acquisitions,10 contact-sheet pages,2400 offline mock method evaluations. Source
manifest verified. Three scaling tests passed (odd-count balance, full artifact
coverage, two-instance fake-transport replay). Added pagination copy to real
outputs and latency field/paired bootstrap metric. `docs/hundred-instance-plan.md`
freezes the design and commands. Live lab VM at149.165.175.89 is currently
network-unreachable from this session; real two-instance gate and full100 run
have not occurred. No claim of completion or merge until verified. Next: restore
VM access, run and audit two new instances, then100, then merge into develop.

Final local check:37 tests pass. A pagination compatibility regression against the
older ten-instance source was found and fixed by copying its single sheet when no
page index exists. SSH to the lab VM failed three times with `Network is unreachable`
under authorized unsandboxed execution; no new live model call was made. The
requested full100 run and its method comparison cannot be reported. No merge to
`develop` was performed because that branch does not exist locally and the live
gate/full-run acceptance work remains incomplete. The task branch preserves the
prepared source and code for continuation without altering the saved pilot.

## Continuation: lab connectivity and live gate

Confirmed client-to-VM TCP22 connectivity outside sandbox. Default SSH auth failed;
user restored `/tmp/cs562-jetstream.sock`, after which Python3.12.3 on VM was
reachable. This identifies the last blocked hop as SSH authentication, with an
earlier transient client route failure. No secret material accessed.

Copied frozen source/code/config to `~/cs562-hundred-20261130` on VM. New-seed
two-instance live gate completed36/36 valid aggregation outputs,22/22 resolved
extractions,0 failures. Cached `--replay-only` succeeded. Downloaded snapshot at
`artifacts/evaluation-100-two-instance`; verified all147 manifest entries,
truth-separated requests, paired worker calls, and ten contact-sheet pages.
The100-instance run is now executing with the same cache. `scripts/audit_hundred_run.py`
will verify completion and paired analysis. No result claim until it finishes.

## Final 100-instance evaluation — November 30, 2026

Network diagnosis: initial sandboxed SSH was denied locally; outside sandbox,
TCP22 reached149.165.175.89, but SSH default authentication failed. The user
restored an authenticated control socket. This identifies the remaining blocked
hop as SSH authentication after the earlier transient client route failure.

The fresh-seed two-instance live gate completed36/36 valid results,22/22
resolved extractions,0 failures; network-free cached replay passed. Downloaded
snapshot `artifacts/evaluation-100-two-instance` was audited for147 manifest
entries, worker pairing, truth/request separation, and ten contact sheets.

The frozen100-base Jetstream run completed1,800/1,800 scheduled attempts,
1,795 valid probabilities, five citation-schema failures, zero transport stop.
1,100/1,100 unique Gemma extraction calls were correct on synthetic glyphs.
100 model-generated structured derivatives inherit parent/root ancestry.
All five failures are lineage (b010 resize/JPEG; b068/b089/b093 cropped replay;
b098 cross-modal), and remain in decision denominators. The pilot's two separate
failures are preserved unchanged. The first36 result rows exactly match the
independent two-instance snapshot.

Verification performed: `--replay-only` succeeded on the VM; local
`scripts/audit_hundred_run.py` verified the final manifest,1,800 unique rows,
paired worker call IDs, derivative ancestry, truth separation, failures, and
66 instruction-versus-lineage paired contrasts. `scripts/report_hundred_comparison.py`
exported the 30 requested metric/condition contrasts to a CSV. Full suite:
37 tests passed. `git diff --check` passed. No Git merge performed.

Result: instruction and lineage each had0/100 premature approvals in all four
replay conditions and retained21/21 eligible independent approvals. Lineage
had1/79 premature independent-condition approvals versus0/79 for instruction.
The instruction baseline again matches lineage on replay decisions; no extra
lineage benefit is established. Bootstrap intervals resample whole bases,
conditional on cached responses. Limits: repeated two-glyph templates, visible
trusted roots, one model pair, and no natural-image or adversarial evaluation.
The remote VM used `~/cs562-hundred-20261130`; local results are
`artifacts/evaluation-100-real` and the paired CSV is
`artifacts/evaluation-100-instruction-vs-lineage.csv`.

Integration: no `develop` branch exists locally or on origin as checked. The
current `prepare-hundred-instance-benchmark` branch is ready to serve as merge
source once the target branch is confirmed. No push or merge in this turn.

## Measured-results report — November 30, 2026

Added `docs/hundred-instance-results.md` and updated README with all 18
method-condition comparisons, instruction-minus-lineage paired intervals,
confidence/latency observations, and the five citation failure cases. The
two-page measured addendum at `output/pdf/562-hundred-instance-results.pdf`
preserves the submitted five-page report. The addendum builder reads frozen
`summary.json`, `paired_differences.json`, and `results.jsonl`; no new model
calls were made. Its two pages were rendered and visually inspected.

Actual verification: `scripts/audit_hundred_run.py` passed (1,800 rows,
1,795 valid, five retained failures, 1,100/1,100 correct extraction calls,
100 model derivatives, 66 instruction-lineage paired contrasts, and two old
pilot failures retained). `unittest discover -s tests -v` passed all 37 tests.
`git diff --check` passed. PDF text comparison confirmed the original five
pages are unchanged and two addendum pages are present. The local `.venv`
does not include pytest, so `python -m pytest` was not used as a passing check.
All 18 documented method-condition rows and ten individually listed paired
contrasts were checked against saved summary and paired-difference JSON.

Measured interpretation: naive pooling made 60–61/100 premature approvals
per replay condition; instruction and lineage made zero in each. Both retained
21/21 eligible independent approvals. Lineage alone made one premature
independent approval and five invalid citations. Lineage therefore has no
observed added replay-decision benefit in this visible-root synthetic setting.
Confidence error is valid-output-only, so the five failures must be assessed
alongside it. Intervals reflect 100 synthetic base clusters and cached model
responses, not repeated model draws or natural-image efficacy.

Next: review the measured report and confirm an integration target. The
historical pilot and frozen evaluation are preserved; no additional live calls
or new experimental conditions are part of this reporting task.
Reporting changes were committed and pushed on
`prepare-hundred-instance-benchmark`; no merge was performed because `develop`
is absent locally and on origin.

## CS 562 poster — December 3, 2026

Created task branch `create-cs562-poster`. Added a reproducible one-page ANSI E
(44 x 34 inch) poster at `output/pdf/cs562-poster-34x44.pdf`, its builder
`scripts/build_cs562_poster.py`, and `docs/poster-speaking-notes.md` with a
90-second opening, short version, Q&A, and print checklist. Updated README.
The poster uses saved actual card images and summary JSON; no model calls or
new experiment were run. It presents the four 60-61/100 naive replay rates,
zero instruction/lineage replay approvals, independent corroboration control,
five lineage citation failures, and the bounded no-added-benefit conclusion.

Verification performed: the saved-run audit passed (1,800 attempts, 1,795
valid, five failures, 1,100/1,100 unique extraction calls correct); all 37
unittest tests passed; `git diff --check` passed. The poster builder asserts
the chart's underlying saved counts. Reopened PDF is one page exactly 44 x
34 inches with key claims present. The final page was rendered to PNG and
visually inspected after layout fixes; no clipping was seen. The lab's printing
service accepts ANSI E PDFs, but the poster has not been submitted or printed.

Limits: poster findings apply to synthetic two-glyph cards with repeated
appearances and trusted visible roots. Its images are offline-generated assets
read by a real model in the evaluation. Next: authors review wording and
submit the PDF with the course's 48-hour lead time, then rehearse the talk.

## Poster text revision — December 3, 2026

Responding to a request for more explanatory poster text, added a visible
research-question paragraph under the evidence example and a next-test paragraph
under the interpretation, filling unused panel space without changing measured
claims or the saved experiment. Rebuilt the 44 x 34 inch PDF and visually
inspected the new full-page render; no overlap or clipping observed. The poster
still requires author review and print submission. Added `.gitattributes` to
mark generated PDFs as binary in Git diffs. No model calls were made.

## Poster layout rebalance — December 3, 2026

The added paragraphs still left large blank regions, so the poster now uses
the lower panels for matched-input/truth separation, a confidence-error
comparison, and the fixed 0.90 decision rule. The error range is generated
directly from the saved summary, with a valid-output footnote so the five
lineage failures remain visible. Rebuilt and rendered the one-page ANSI E PDF;
the final preview was visually inspected for fit and clipping. No experiment
settings, model calls, or benchmark outputs changed. Printing remains the next
external step after author review.
Final checks: PDF is one page at 44 x 34 inches; extracted labels and
confidence values agree with saved summary JSON; `git diff --check` passed;
all 37 unittest tests passed.

## Poster rubric labels — December 4, 2026

The course rubric explicitly asks for overview, methods, visual results, and
conclusions. Updated poster headings to identify `PROJECT OVERVIEW`, `RESULTS`,
and `METHODS + CONCLUSIONS`; the method list and conclusion callout are now
named inside the right panel. Measured figures and experimental design remain
unchanged. Rebuilt and visually inspected the one-page print PDF; it still
needs author review and submission for printing.
Verified PDF text contains all four rubric components and the headline rates,
the page remains exactly 44 x 34 inches, and `git diff --check` passed.

## Integrated final report — December 4, 2026

Created task branch `write-final-report` from the clean poster branch. Rewrote
the prospective proposal and separate addendum into a single completed-project
report at `docs/final-report.md` and a five-page PDF at
`output/pdf/cs562-final-report.pdf`. Added a reproducible ReportLab builder,
`scripts/build_final_report.py`, that checks all six printed result-table rows,
five failure IDs, selected paired contrasts, and the saved summary before
rendering a vector results chart. Added `docs/final-report-readiness.md` and a
README link. The older proposal and addendum remain preserved.

The report integrates the research question, verified prior work, actual
three-method protocol, six paired conditions, oracle and metric denominators,
100-base results, citation failures, uncertainty, limitations, reproducibility,
AI assistance, and a bounded conclusion. It explicitly labels the broader
proposal's related-view, ablation, reconciliation, adversarial, and real-model
hash/perceptual work as unrun; no model call or dataset change was made.
Updated README's former offline-only opening to distinguish the preserved mock
pilot from the completed opt-in real-model evaluation.

Actual verification: `scripts/audit_hundred_run.py` passed with 1,800 rows,
1,795 valid probabilities, five failures, and 1,100/1,100 correct unique
extractions. All 37 unittest tests passed. The report builder passed its
saved-artifact assertions, PDF extraction confirmed five pages and no stale
"empirical results unavailable" statement, `git diff --check` passed, and all
five PDF pages were rendered/visually inspected after pagination fixes.

Remaining before submission: both authors should review the text, author and
AI-use statements, references, and any course-specific page/format instructions
not supplied with the rubric. No further experiment is required to support
the stated controlled-setting claim; broader effectiveness claims would need
new appearances, less visible/contested ancestry, and repeated model samples.

## Poster reviewer Q&A and case audit — December 5, 2026

Created task branch `prepare-poster-reviewer-answers` from the clean final-report
branch. Audited saved per-instance and worker rows for questions about the
instruction/lineage null result, 60-61 naive approvals, 21 eligible independent
approvals, five citation failures, and the single lineage control error. Added
`docs/poster-reviewer-qa.md`, linked it from speaking notes and README, and
updated the final report's results/failure analysis plus its generated PDF.
No new model calls, dataset changes, or post-hoc result repairs were made.

Case-level findings: the first acquisition read 1 on 60 bases (42 Y=1,
18 Y=0) and 0 on 40 (32 Y=0, 8 Y=1). Naive exact replay `b013` and cropped
replay `b015` each returned 27/28 and approved despite three displayed zeros.
Lineage independent case `b057` returned 27/28 on three distinct zero readings,
while its oracle was 1/28; naive/instruction were near 1/28. The five lineage
schema failures cited root IDs in place of report IDs. Possible ID-type
confusion is a hypothesis; no prompt ablation was run.

The rebuilt final report remains five pages; the updated result/discussion pages
were rendered and visually inspected. Verification: `scripts/audit_hundred_run.py`
passed (1,800 rows, 1,795 valid, five failures, 1,100/1,100 extraction calls),
all 37 unittest tests passed, the report builder's new case assertions passed,
and `git diff --check` passed. Next: both authors review the case explanations
before submission.

## Poster count labels — December 5, 2026

Revised the poster's slash-form approval counts to plain-language labels:
"ZERO" and "none" for guided replay approvals, with "100 cases in each replay
condition" stated above the chart. The independent control now says all 21
eligible approvals were retained and identifies the 79 ineligible cases in
words. The underlying saved counts and analysis are unchanged. Rebuilt the
poster PDF, rendered its single page, visually inspected the layout, and ran
`git diff --check`. No model calls or new evaluation were run. Next: author
review and print submission.

## Follow-up experiment preparation — December 5, 2026

Created task branch `design-follow-up-experiments`, carrying forward the
uncommitted poster/report edits without discarding them. Added
`docs/follow-up-experiment-design.md` for provenance stress, held-out
appearances/natural images, repeated responses and smaller models, plus a
deterministic trusted-root Bayesian comparator. These are proposed tests, not
new empirical claims. Added `scripts/deterministic_baseline.py` and focused
tests; it uses cached worker observations and trusted provenance for estimation,
then reads oracle values only for evaluation. README links the design and exact
offline command.

Actual verification: all 40 unit tests passed, `git diff --check` passed, and
the deterministic script ran against the hashed saved 100-base artifacts in a
temporary output directory. It produced 600 rows, all valid, with zero
premature approvals and zero mean absolute oracle error in each condition;
all 21 eligible independent approvals were retained. This exact agreement is
expected because the cached model readings matched their evaluator values.
No new model call, new image corpus, smaller-model check, or repeated-response
experiment was performed. Next: choose and license a natural-image corpus,
verify a smaller lab model endpoint/allocation, freeze the new dataset and
prompts, then run the proposed two-base gate before any larger live study.

## Follow-up experiments in progress — December 5, 2026

Created `run-follow-up-experiments` while preserving prior uncommitted work.
The new opaque-ancestry aggregator stress runner uses the frozen 100-base
Gemma reports and makes new GPT-OSS 120B calls across three matched methods,
three conditions, and three response replicates. Its first two-base gate had
54 valid responses but failed replay because graph nodes came from an unordered
set. The version 1 output is retained locally and on the VM and excluded from analysis. Version 2
sorts graph nodes before seeded shuffling and hashes the runner in its resolved
configuration. Its fresh two-base gate returned 54/54 valid outputs, replayed
without network, and passed a local request/truth-separation audit. The
100-base extension was stopped after 928 saved rows (including two schema
failures) because a code audit found that lineage's
consolidated input omitted the worker descriptions present in instruction's
input. The partial version 2 output is preserved and excluded from method
conclusions. Version 3 retains the descriptions and freezes a 100-base
single-response main arm plus a separate 20-base, three-response repeat arm.
The analysis audit now checks that naive, instruction, and lineage receive the
same multiset of model observations and descriptions. It rejects the saved
version 2 gate and passes the version 3 gate. Version 3 main's two-base gate
returned 18/18 valid outputs, replayed from cache, and passed local audit.
The version 3 main arm later completed 900/900 rows (898 valid, two naive
citation-ID typo failures), replayed from cache, and passed the local
matched-content/truth-separation/coverage audit. Instruction had zero
premature approvals in both one-root conditions; lineage had 60/100 in each,
and naive had 59/100 and 60/100. All methods retained 21/21 eligible
independent approvals; lineage had one premature approval among 79
ineligible. The saved chart was visually inspected. This reflects the
version 3 prompt/interface: lineage saw all derivative IDs inside grouped
rows and received a shorter instruction, so the difference does not isolate
trusted-ancestry effectiveness. The separate 20-base, three-response repeat
arm completed 540/540 attempts (539 valid, one model abstention, no failures),
replayed from cache, and passed the local matched-content and request audits.
Across its 60 one-root three-report responses per method, premature approvals
were 30 naive, zero instruction, and 30 lineage; for six-report responses they
were 30, one, and 31. These repeats are clustered within 20 bases and remain
separate from the 100-base main arm.
The post-hoc, explicitly exploratory one-citation-per-root diagnostic then
completed 180/180 valid outputs across 20 bases and three response replicates,
with no premature one-root approvals and all 18 eligible independent
approvals retained. It replayed from cache and passed local source pairing,
one-visible-citation-per-root, and request/truth-separation checks. Its prompt
and representation both changed after the version 3 outcome, so improvement
cannot be attributed to only one change or treated as confirmatory evidence.

Generated 20 balanced held-out font glyphs (seed 20261207) and selected eight
attributed Wikimedia Commons cat/dog photos under CC BY/CC BY-SA licenses.
Image manifests contain byte hashes; evaluator labels are separate. The font
contact sheet and natural-photo contact sheet were visually inspected. The
Gemma font check completed 60/60 correct responses across 20 images and three
replicates; the natural-photo check completed 24/24 correct responses across
eight selected images and three replicates. Both two-image gates and full runs
replayed from cache. Audits found no evaluator labels in model requests;
natural-photo requests also exclude filenames/source metadata. These small,
easy-appearance checks do not establish broad generalization. The user chose
to use only the verified 120B aggregator, so no smaller-model arm will run.

Actual verification: all 49 unit tests passed; `git diff --check` found no
whitespace errors (Git printed only a line-ending warning for the unchanged
pilot CSV); `scripts/audit_hundred_run.py` passed; the original offline pilot
command still ran. Both vision summaries were evaluated locally after response
capture. The completed main and repeat stress arms and canonical diagnostic
passed network-free replay and local audits. Main-arm whole-base paired
intervals, token/latency summaries, failure details, and a visually inspected
comparison chart are saved in `analysis.json` and companion files. No smaller
aggregator was tested, per the user's choice. Next: review the exploratory
results with the authors and, if desired, preregister a prompt-versus-format
ablation on fresh bases before changing the poster's original claim.

## Follow-up final audit — December 6, 2026

Branch `run-follow-up-experiments` retains the prior uncommitted poster/report
edits and the new experimental code, data, raw caches, and reports. The original
100-base poster result and PDF remain unchanged by follow-up outcomes. Added
`docs/follow-up-results.md`, source attribution, a diagnostic protocol, and
poster speaking/Q&A notes that explicitly separate later exploratory findings
from the printed poster. No smaller aggregator was run, per user direction;
no new dependence model for related views or forged-lineage study was added.
Final checks on December 6: 49 unittest tests passed; the original saved
100-base audit passed (1,800 rows, 1,795 valid, five retained failures);
`scripts/audit_vision_followups.py` passed both source-hash and request
boundaries (60/60 font and 24/24 selected-photo responses correct);
both stress analyses regenerated from saved caches (900 main and 540 repeat
rows); canonical analysis regenerated all 180 responses with paired worker
call IDs and one model-visible citation per root;
`scripts/audit_followup_results.py` checked the report's headline counts;
`git diff --check` had no whitespace errors, only an existing pilot CSV
line-ending warning. The original offline pilot command ran and wrote 90 mock
diagnostics. All included live arms passed cache-only replay before local analysis;
the excluded version 1 gate failed replay as documented above.
The main comparison PNG was visually inspected and uses plain-language zero
labels. No commit, push, or poster-print submission was performed in this turn.
