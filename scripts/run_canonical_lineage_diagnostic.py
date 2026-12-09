"""Exploratory repair: one model-visible row and citation ID per trusted root."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from provenance_pilot.checkpoint import atomic_json, read_json
from provenance_pilot.core import ProvenanceError
from provenance_pilot.vision.client import Session, ConfigurationError
from provenance_pilot.vision.protocol import AGG_SCHEMA, AGG_PROMPT
from scripts.run_provenance_stress import CONDITIONS, alias, load, selected, validate

PROMPT = (AGG_PROMPT + " Trusted code has already consolidated the reports: each row is exactly one "
          "independent acquisition. Use its observation once, regardless of how many interpretations are listed. "
          "Cite only the single evidence_id shown in each row.")
SEED = 20261205


def prepare(base, registry, reports):
    groups = {}
    for report in reports:
        if report["status"] != "ok" or report["observation"] not in (0, 1):
            return None, [], "abstain: unresolved worker report"
        try:
            roots = registry.validate(report["evidence_id"])
        except ProvenanceError:
            return None, [], "abstain: unknown or invalid ancestry"
        if len(roots) != 1:
            return None, [], "abstain: multiple acquisition roots"
        root = next(iter(roots))
        groups.setdefault(root, []).append(report)
    if any(len({r["observation"] for r in group}) != 1 for group in groups.values()):
        return None, [], "abstain: conflicting root interpretations"
    rows = []
    for root, group in sorted(groups.items()):
        rows.append({"root_id": alias(SEED, base, root, "a"),
                     "evidence_id": alias(SEED, base, group[0]["call_id"], "r"),
                     "observation": group[0]["observation"],
                     "interpretations": [r["description"] for r in group]})
    return {"reports": rows}, [row["evidence_id"] for row in rows], "ok"


def run(source, config, output, instances=2, replicates=3, replay_only=False, transport=None):
    source, output = Path(source), Path(output)
    config = read_json(config) if isinstance(config, (str, Path)) else config
    registry, by_call, by_evidence, baseline = load(source)
    bases = sorted({base for base, _ in baseline})
    if not 1 <= instances <= len(bases) or not 1 <= replicates <= 10:
        raise ValueError("invalid count")
    identity = {"purpose": "post-hoc exploratory interface repair, not confirmatory method comparison",
        "config": config, "replicates": replicates, "seed": SEED, "prompt": PROMPT,
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "worker_hash": hashlib.sha256((source / "worker_reports.jsonl").read_bytes()).hexdigest(),
        "provenance_hash": hashlib.sha256((source / "provenance.jsonl").read_bytes()).hexdigest(),
        "results_hash": hashlib.sha256((source / "results.jsonl").read_bytes()).hexdigest()}
    output.mkdir(parents=True, exist_ok=True)
    identity_file = output / "resolved_config.json"
    if identity_file.exists() and read_json(identity_file) != identity:
        raise ConfigurationError("incompatible resume")
    if not identity_file.exists():
        atomic_json(identity_file, identity)
    session = Session(config, output / "cache", transport, replay_only)
    result_file = output / "results.json"
    saved = read_json(result_file) if result_file.exists() else {}
    rows = {}
    for base in bases[:instances]:
        for condition in CONDITIONS:
            reports, evaluator = selected(base, condition, by_call, by_evidence, baseline)
            payload, report_ids, pre_status = prepare(base, registry, reports)
            for replicate in range(replicates):
                key = f"{base}|{condition}|{replicate}|canonical_lineage"
                if pre_status == "ok":
                    entry = session.call(key, "aggregator", [{"role": "system", "content": PROMPT},
                        {"role": "user", "content": json.dumps(payload, sort_keys=True)}], AGG_SCHEMA)
                    probability, status, citations = validate(entry, report_ids)
                    call_id, latency = entry["call_id"], entry["latency_seconds"]
                else:
                    probability, status, citations, call_id, latency = None, pre_status, [], None, None
                approved = probability is not None and probability >= .9
                row = {"base_id": base, "condition": condition, "replicate": replicate,
                    "method": "canonical_lineage", "status": status, "probability": probability,
                    "citations": citations, "call_id": call_id, "latency_seconds": latency,
                    "worker_call_ids": [r["call_id"] for r in reports],
                    "approved": approved, "oracle_posterior": evaluator["oracle_posterior"],
                    "oracle_approved": evaluator["oracle_approved"], "y": evaluator["y"],
                    "premature_approval": approved and not evaluator["oracle_approved"],
                    "absolute_oracle_error": abs(probability-evaluator["oracle_posterior"]) if probability is not None else None}
                if key in saved and saved[key] != row:
                    raise ConfigurationError("saved result mismatch")
                rows[key] = row
                atomic_json(result_file, {**saved, **rows})
    return list(rows.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="artifacts/evaluation-100-real")
    parser.add_argument("--config", default="configs/jetstream-vision.json")
    parser.add_argument("--output", required=True)
    parser.add_argument("--instances", type=int, default=2)
    parser.add_argument("--replicates", type=int, default=3)
    parser.add_argument("--replay-only", action="store_true")
    args = parser.parse_args()
    result = run(args.source, args.config, args.output, args.instances, args.replicates, args.replay_only)
    print(json.dumps({"rows": len(result), "valid": sum(r["status"] == "ok" for r in result),
                      "failures": sum(r["status"].startswith("failure:") for r in result)}))
