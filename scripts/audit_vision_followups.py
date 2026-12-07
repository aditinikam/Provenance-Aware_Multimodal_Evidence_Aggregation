"""Read-only audit of the separate held-out and natural vision checks."""
import hashlib
import json
from collections import defaultdict
from pathlib import Path


def audit(source, output, expected_images, expected_replicates):
    source, output = Path(source), Path(output)
    manifest = json.loads((source / "manifest.json").read_text())
    images = manifest["images"]
    assert len(images) == expected_images
    assert len({item["id"] for item in images}) == expected_images
    for item in images:
        assert hashlib.sha256((source / item["path"]).read_bytes()).hexdigest() == item["sha256"]
    rows = list(json.loads((output / "worker_results.json").read_text()).values())
    assert len(rows) == expected_images * expected_replicates
    by_image = defaultdict(list)
    for row in rows:
        by_image[row["image_id"]].append(row)
        assert row["origin"] == "model_response"
    assert set(by_image) == {item["id"] for item in images}
    assert all({r["replicate"] for r in group} == set(range(expected_replicates)) for group in by_image.values())
    requests = list((output / "cache").glob("*.request.json"))
    assert len(requests) == len(rows)
    forbidden = ("expected_observation", "evaluator_labels", "oracle_posterior", "fixture_reading", "source_page", "download_url")
    for path in requests:
        request = json.loads(path.read_text())["request"]
        assert not any(word in json.dumps(request) for word in forbidden)
        user = request["messages"][1]["content"]
        assert len(user) == 1 and user[0]["type"] == "image_url"
    evaluation = json.loads((output / "extraction_evaluation.json").read_text())
    summary = json.loads((output / "summary.json").read_text())
    assert len(evaluation) == len(rows)
    assert summary["attempted"] == len(rows)
    assert summary["correct"] == sum(r["correct"] is True for r in evaluation)
    assert summary["valid"] == sum(r["correct"] is not None for r in evaluation)
    return summary


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1] / "artifacts"
    for source, output, n in (("heldout-font-20261207", "heldout-vision-20261207", 20),
                              ("natural-photos-20261205", "natural-vision-20261205", 8)):
        print(source, audit(root/source, root/output, n, 3))
