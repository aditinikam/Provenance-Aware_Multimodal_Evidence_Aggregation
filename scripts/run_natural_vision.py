"""Opt-in natural-photo cat/dog extraction with evaluator-only labels."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from provenance_pilot.checkpoint import atomic_json, read_json
from provenance_pilot.vision.client import Session, ConfigurationError, image_content
from provenance_pilot.vision.protocol import WORKER_SCHEMA, validate_worker
from scripts.run_heldout_vision import evaluate

PROMPT = ("Look at the supplied photograph. Return observation=1 if its main animal is a cat, "
          "observation=0 if its main animal is a dog. Return a concise description and abstain=false. "
          "If neither, both, or ambiguous, return observation=null and abstain=true. "
          "Do not infer labels from filenames, provenance, or metadata; use only visible pixels.")


def run(source, config, output, instances=2, replicates=3, replay_only=False, transport=None):
    source, output = Path(source), Path(output)
    config = read_json(config) if isinstance(config, (str, Path)) else config
    manifest = read_json(source / "manifest.json")
    images = manifest["images"]
    if not 1 <= instances <= len(images) or not 1 <= replicates <= 10:
        raise ValueError("invalid count")
    if len({item["id"] for item in images}) != len(images):
        raise ValueError("duplicate image ID")
    for item in images:
        if hashlib.sha256((source / item["path"]).read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError("image hash mismatch")
    identity = {"config": config, "manifest_sha256": hashlib.sha256((source / "manifest.json").read_bytes()).hexdigest(),
                "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "replicates": replicates,
                "prompt": PROMPT}
    output.mkdir(parents=True, exist_ok=True)
    identity_file = output / "resolved_config.json"
    if identity_file.exists() and read_json(identity_file) != identity:
        raise ConfigurationError("incompatible resume")
    if not identity_file.exists():
        atomic_json(identity_file, identity)
    session = Session(config, output / "cache", transport, replay_only)
    saved_file = output / "worker_results.json"
    saved = read_json(saved_file) if saved_file.exists() else {}
    rows = {}
    for item in images[:instances]:
        payload = (source / item["path"]).read_bytes()
        for replicate in range(replicates):
            key = item["id"] + "|" + str(replicate)
            messages = [{"role": "system", "content": PROMPT},
                        {"role": "user", "content": [image_content(payload, item["modality"], config["image_detail"])]}]
            entry = session.call(key, "worker", messages, WORKER_SCHEMA)
            parsed, status = validate_worker(entry)
            row = {"image_id": item["id"], "replicate": replicate, "payload_sha256": item["sha256"],
                   "call_id": entry["call_id"], "status": status,
                   "observation": parsed["observation"] if parsed else None,
                   "description": parsed["description"] if parsed else "", "origin": "model_response"}
            if key in saved and saved[key] != row:
                raise ConfigurationError("saved result mismatch")
            rows[key] = row
            atomic_json(saved_file, {**saved, **rows})
    return list(rows.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="artifacts/natural-photos-20261205")
    parser.add_argument("--config", default="configs/jetstream-vision.json")
    parser.add_argument("--output", required=True)
    parser.add_argument("--instances", type=int, default=2)
    parser.add_argument("--replicates", type=int, default=3)
    parser.add_argument("--replay-only", action="store_true")
    args = parser.parse_args()
    rows = run(args.source, args.config, args.output, args.instances, args.replicates, args.replay_only)
    print(json.dumps({"rows": len(rows), "valid": sum(r["status"] == "ok" for r in rows)}))
