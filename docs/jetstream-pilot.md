# Jetstream vision + text pilot

November 8, 2026. Gemma extracts pixels; GPT-OSS aggregates text. This is a
preliminary synthetic-stimulus experiment with actual remotely served models.

## Verified service and access

Official service instructions identify the deployed names as `gemma-4-31b-it`
and `gpt-oss-120b`. The original proposed Gemma URL omitted `-it`; use:

- https://llm.jetstream-cloud.org/gemma-4-31b-it/v1/
- https://llm.jetstream-cloud.org/gpt-oss-120b/v1/

References, checked November 8:
- https://docs.jetstream-cloud.org/inference-service/api/
- https://docs.jetstream-cloud.org/inference-service/overview/

The documented community inference service is free and consumes no Jetstream
SUs. Direct API access is restricted to Jetstream/IU networks, with no key needed.
The user supplied their lab VM and authenticated SSH themselves. This is not an
independent audit of their allocation account. No paid provider fallback exists.
This Mac returned401 on direct access. A CPU-only lab VM is sufficient; model
inference runs remotely. No models, GPU runtime, or Python dependencies were
downloaded. The pipeline requires only the standard library when consuming the
already-generated raster dataset.

## Capability gate and frozen design

`scripts/jetstream_image_probe.py` sends one0 card and one1 card in separate
requests. Both use exactly: `Read the digit displayed in the image. Return only 0 or 1.`
Expected values, source filenames and fixture readings appear only in local
evaluator records. Both real responses were correct; saved records are in
`artifacts/jetstream-capability`. This confirms basic image capability, not general
vision accuracy. The probes use b000-a0 and b004-a0 from the same small dataset;
this is development data, not a held-out evaluation.

The experiment retains the existing seed562 ten-instance paired dataset and six
conditions: single raster, exact replay, resize/JPEG, cropped replay, cross-modal,
and independent acquisitions. Transformations and acquisition-dependence model
are unchanged from `docs/real-vision-pilot.md`. Original/resize/JPEG/crop bytes go
to Gemma. A distinct crop-reading call produces the structured cross-modal
record; trusted code attaches its parent and root. Fixture records never replace
failed extraction. Each base has11 unique extraction calls reused across three
aggregation methods; repeated calls/images are not independent base instances.

The three methods share worker reports and `gpt-oss-120b` settings. Naive uses the
general instruction; instruction adds explicit ancestry/deduplication guidance;
lineage groups in trusted code and abstains on unresolved interpretations.
All three can see trusted roots; naive can spontaneously use them. There is no
forced source-counting policy. No prompts were revised after observing outcomes.
The first two bases were run and inspected before extending the same cached run
to ten. A hallucinated citation in the two-instance stage remained a failure.

Configuration: `configs/jetstream-vision.json`, max2048 output tokens, low reasoning
for GPT-OSS, no reasoning override for Gemma, provider-default sampling, one-second
minimum request interval. Both models receive strict structured-output schemas;
semantic validation separately checks observations, probabilities and citations.
Every valid aggregation probability comes from the model. Root conflicts remain
visible; unavailable output is never replaced by the analytical oracle.

## Commands on an authorized VM

```sh
python3 scripts/jetstream_image_probe.py \
  --zero-card artifacts/transformations/evidence/b000-a0-png.png \
  --one-card artifacts/transformations/evidence/b004-a0-png.png \
  --output NEW_PROBE_DIRECTORY
python3 -m provenance_pilot.vision.run --config configs/jetstream-vision.json \
  --instances 2 --output artifacts/jetstream-pilot
# Inspect before extending; same code/config/source and same output directory:
python3 -m provenance_pilot.vision.run --config configs/jetstream-vision.json \
  --instances 10 --output artifacts/jetstream-pilot
# Reproduce exports using cached calls only:
python3 -m provenance_pilot.vision.run --config configs/jetstream-vision.json \
  --instances 10 --output artifacts/jetstream-pilot --replay-only
```

No API key is needed in this direct VM mode. The Jetstream transport never reads
the locally stored Gemini key. HTTP errors stop further requests without retries;
uncertain interrupted calls are preserved, and incompatible resumes are rejected.

## Interpretation and outputs

Per-case results, summaries, matching availability, paired bootstrap differences,
raw requests/responses, usage, latency, content hashes, provenance and contact
sheets are saved. Extraction scoring compares observations to evaluator-only
acquisition values. Confidence/Brier scores use hidden-state labels only after
model calls. Decisions retain failures in denominators. Exact/perceptual matching
remain offline diagnostics, not extra LLM arms. LLM citations do not expose an
internal grouping, so their matching errors are undefined rather than zero.

The ten bases are the bootstrap resampling unit; all methods/conditions and cached
derivatives stay together. Intervals describe synthetic-base variability conditional
on these model responses, not model-sampling variability or real-world defense
effectiveness. Known seven-segment glyphs, repeated layouts, trusted metadata,
shared development/evaluation cases, and small eligibility denominators limit
conclusions. Calibration roots remain separate, but appearance templates overlap.
No related-view condition, adversarial attack suite, real-world independence
inference, or100-instance real-model run is included.

## Completed pilot outcome

Ten instances completed November8:110/110 correct extraction calls,180 aggregation
attempts,178 valid outputs,2 citation failures (both lineage),0 abstentions.
Naive premature approvals were4/10 in each of four replay conditions; instruction
and lineage were0/10. All three retained2/2 eligible independent approvals. These
small controlled results do not establish an incremental lineage benefit over
instructions. Lineage additionally had one resize/JPEG probability error.

Saved at `artifacts/jetstream-pilot`; initial two-instance snapshot is retained
separately.290 model calls reported144,649 total tokens and227.51 seconds of summed
call latency. Local network-disabled replay reproduces every saved file hash.
Audit: `.venv/bin/python scripts/audit_jetstream_run.py`. Report generation:
`.venv/bin/python scripts/build_jetstream_report.py`. The new report addendum is
`output/pdf/562-with-jetstream-preliminary-results.pdf`.34 tests pass; original
pilot outputs are unchanged. Local deployment revision and dirty-source hashes
are in `artifacts/jetstream-deployment.json` because the remote copy has no Git
checkout. No100-instance model evaluation was run.
