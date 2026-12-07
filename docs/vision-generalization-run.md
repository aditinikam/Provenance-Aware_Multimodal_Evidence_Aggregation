# Separate vision generalization checks

Frozen before live calls on December 5, 2026. These checks measure **Gemma's
image extraction**, not aggregation or provenance-defense effectiveness. The
original 100-base result and poster remain separate.

## Held-out synthetic font

`scripts/generate_heldout_glyphs.py` uses seed 20261207 to produce 20 balanced
0/1 images in a font style absent from the seven-segment benchmark, with
color, position, and rotation variation. The source manifest has image hashes;
expected digits live only in `evaluator_labels.json`. The previously frozen
Gemma worker prompt and schema are reused. Three model responses per image
measure response variation, but the 60 responses are clustered within 20
images. The contact sheet is for human readability inspection.

## Natural photographs

Eight Wikimedia Commons photographs were selected **before seeing model
outputs**: four clearly showing a cat and four a dog. The binary rule is
1=cat, 0=dog; ambiguous/mixed images should yield abstention. The sources,
creators, CC BY or CC BY-SA licenses, URLs, and byte hashes are recorded in
`artifacts/natural-photos-20261205/manifest.json`. The readable credit list is
in `natural-photo-attribution.md`. Model requests contain only image bytes and
the frozen cat/dog prompt; filenames and labels are
excluded. Evaluator labels remain in `evaluator_labels.json` locally and are
joined after extraction. Three responses per image test response variation.
This is a tiny convenience sample with easy visual labels, not a representative
natural-image benchmark. The cat/dog task is also different from the binary
sensor task, so accuracy rates should not be pooled.

For both checks, run two images first, verify cache-only replay, then extend
the same compatible output to the full set. Retain failures and abstentions.
No smaller model is tested because the user elected to use only the verified
120B aggregator endpoint. No paid fallback is configured.
