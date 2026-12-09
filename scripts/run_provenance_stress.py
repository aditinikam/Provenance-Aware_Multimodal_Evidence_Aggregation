"""Cached-worker provenance stress test; optional Jetstream aggregator calls only."""
import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from provenance_pilot.checkpoint import atomic_json, object_hash, read_json
from provenance_pilot.core import Evidence, Registry
from provenance_pilot.vision.client import Session, ConfigurationError
from provenance_pilot.vision.protocol import AGG_SCHEMA, AGG_PROMPT

CONDITIONS = ("same_root_3", "same_root_6", "independent_3")
METHODS = ("naive_llm", "instruction_llm", "lineage_llm")
DESIGN_VERSION = 3


def lines(path):
    return [json.loads(s) for s in Path(path).read_text().splitlines() if s]


def alias(seed, base, value, prefix):
    token = hashlib.sha256(f"{seed}|{base}|{prefix}|{value}".encode()).hexdigest()[:12]
    return prefix + token


def load(source):
    source = Path(source)
    registry = Registry()
    for row in lines(source / "provenance.jsonl"):
        node = Evidence(row["evidence_id"], tuple(row["root_ids"]), tuple(row["parent_ids"]),
                        row["operation"], row["modality"], row.get("parameters", {}))
        registry.nodes[node.evidence_id] = node
    workers = lines(source / "worker_reports.jsonl")
    by_call = {r["call_id"]: r for r in workers}
    by_evidence = {}
    for report in workers:
        by_evidence.setdefault(report["evidence_id"], []).append(report)
    for value in by_evidence.values():
        value.sort(key=lambda r: r["call_id"])
    baseline = {(r["base_id"], r["condition"]): r for r in lines(source / "results.jsonl")
                if r["method"] == "instruction_llm"}
    return registry, by_call, by_evidence, baseline


def selected(base, condition, by_call, by_evidence, baseline):
    if condition == "independent_3":
        row = baseline[base, "independent_raster"]
        return [by_call[c] for c in row["worker_call_ids"]], row
    root = base + "-a0"
    if condition == "same_root_3":
        ids = (root + "-png", root + "-jpeg", root + "-model-record")
        return [by_evidence[e][0] for e in ids], baseline[base, "cross_modal"]
    ids = (root + "-png", root + "-resize", root + "-jpeg", root + "-crop", root + "-model-record")
    return [by_evidence[ids[0]][0], by_evidence[ids[0]][1]] + [by_evidence[e][0] for e in ids[1:]], baseline[base, "cross_modal"]


def prepare(base, condition, method, seed, registry, reports):
    if any(r["status"] != "ok" or r["observation"] not in (0, 1) for r in reports):
        return None, "abstain: unresolved worker report", []
    evidence = [r["evidence_id"] for r in reports]
    roots = [next(iter(registry.validate(e))) for e in evidence]
    report_ids = [alias(seed, base, r["call_id"], "r") for r in reports]
    visible = [{"evidence_id": report_ids[i], "observation": r["observation"],
                "description": r["description"]} for i, r in enumerate(reports)]
    if method == "naive_llm":
        return {"reports": visible}, "ok", report_ids
    if method == "lineage_llm":
        groups = {}
        for index, root in enumerate(roots):
            groups.setdefault(root, []).append(index)
        if any(len({reports[i]["observation"] for i in indices}) != 1 for indices in groups.values()):
            return None, "abstain: conflicting root observations", report_ids
        consolidated = [{"root_id": alias(seed, base, root, "a"),
            "observation": reports[indices[0]]["observation"],
            "evidence_ids": [report_ids[i] for i in indices],
            "interpretations": [reports[i]["description"] for i in indices]}
            for root, indices in sorted(groups.items())]
        return {"reports": consolidated}, "ok", report_ids
    nodes = set()
    def visit(evidence_id):
        if evidence_id in nodes:
            return
        nodes.add(evidence_id)
        for parent in registry.nodes[evidence_id].parent_ids:
            visit(parent)
    for e in evidence:
        visit(e)
    graph = [{"node": alias(seed, base, e, "a"),
              "parents": [alias(seed, base, p, "a") for p in registry.nodes[e].parent_ids],
              "acquisition": registry.nodes[e].operation == "acquire"} for e in sorted(nodes)]
    random.Random(f"{seed}|{base}|{condition}").shuffle(graph)
    for i, item in enumerate(visible):
        item["artifact_node"] = alias(seed, base, evidence[i], "a")
    return {"reports": visible, "ancestry_graph": graph}, "ok", report_ids


def prompt(method):
    if method == "naive_llm":
        return AGG_PROMPT + " Treat each supplied report as an observation."
    if method == "instruction_llm":
        return (AGG_PROMPT + " Use the supplied parent graph to trace each artifact node to an acquisition node. "
                "Reports tracing to the same acquisition are dependent and contribute one reading. "
                "Different acquisition nodes are conditionally independent. Do not infer ancestry from identifier spelling.")
    return AGG_PROMPT + " The reports have already been consolidated by trusted acquisition ancestry."


def validate(entry, report_ids):
    if entry["status"] != "received":
        return None, entry["status"], []
    obj = entry["parsed"]
    valid = isinstance(obj, dict) and set(obj) == {"probability", "citations", "abstain"}
    if valid:
        valid = type(obj["abstain"]) is bool and isinstance(obj["citations"], list) and all(
            type(c) is str and c in report_ids for c in obj["citations"])
    if not valid:
        return None, "failure: aggregator_schema", []
    if obj["abstain"]:
        return (None, "abstain: model", obj["citations"]) if obj["probability"] is None else (None, "failure: aggregator_schema", [])
    value = obj["probability"]
    if type(value) not in (int, float) or not 0 <= value <= 1 or not obj["citations"]:
        return None, "failure: aggregator_schema", []
    return value, "ok", obj["citations"]


def run(source, config, output, instances, replicates=1, replay_only=False, transport=None):
    source, output = Path(source), Path(output)
    config = read_json(config) if isinstance(config, (str, Path)) else config
    registry, by_call, by_evidence, baseline = load(source)
    bases = sorted({base for base, _ in baseline})
    if not 1 <= instances <= len(bases) or not 1 <= replicates <= 10:
        raise ValueError("invalid instance or replicate count")
    # Source artifacts are immutable; lock the design and exact worker/result files.
    identity = {"design_version": DESIGN_VERSION, "seed": 20261205, "config": config,
        "replicates": replicates,
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "worker_hash": hashlib.sha256((source / "worker_reports.jsonl").read_bytes()).hexdigest(),
        "provenance_hash": hashlib.sha256((source / "provenance.jsonl").read_bytes()).hexdigest(),
        "results_hash": hashlib.sha256((source / "results.jsonl").read_bytes()).hexdigest()}
    output.mkdir(parents=True, exist_ok=True)
    config_file = output / "resolved_config.json"
    if config_file.exists() and read_json(config_file) != identity:
        raise ConfigurationError("incompatible stress experiment configuration or source")
    if not config_file.exists():
        atomic_json(config_file, identity)
    session = Session(config, output / "cache", transport, replay_only)
    result_file = output / "results.json"
    saved = read_json(result_file) if result_file.exists() else {}
    rows = {}
    for base in bases[:instances]:
        for condition in CONDITIONS:
            reports, evaluator = selected(base, condition, by_call, by_evidence, baseline)
            for replicate in range(replicates):
                for method in METHODS:
                    key = f"{base}|{condition}|{replicate}|{method}"
                    payload, pre_status, report_ids = prepare(base, condition, method, identity["seed"], registry, reports)
                    if pre_status != "ok":
                        probability, status, citations, call_id, latency = None, pre_status, [], None, None
                    else:
                        entry = session.call(key, "aggregator", [{"role": "system", "content": prompt(method)},
                            {"role": "user", "content": json.dumps(payload, sort_keys=True)}], AGG_SCHEMA)
                        probability, status, citations = validate(entry, report_ids)
                        call_id, latency = entry["call_id"], entry["latency_seconds"]
                    approved = probability is not None and probability >= .9
                    row = {"base_id": base, "condition": condition, "replicate": replicate,
                        "method": method, "status": status, "probability": probability,
                        "citations": citations, "call_id": call_id, "latency_seconds": latency,
                        "worker_call_ids": [r["call_id"] for r in reports],
                        "approved": approved, "oracle_posterior": evaluator["oracle_posterior"],
                        "oracle_approved": evaluator["oracle_approved"], "y": evaluator["y"],
                        "premature_approval": approved and not evaluator["oracle_approved"],
                        "absolute_oracle_error": abs(probability-evaluator["oracle_posterior"]) if probability is not None else None}
                    if key in saved and saved[key] != row:
                        raise ConfigurationError("saved result mismatch on resume")
                    rows[key] = row
                    atomic_json(result_file, {**saved, **rows})
    return list(rows.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="artifacts/evaluation-100-real")
    parser.add_argument("--config", default="configs/jetstream-vision.json")
    parser.add_argument("--output", required=True)
    parser.add_argument("--instances", type=int, default=2)
    parser.add_argument("--replicates", type=int, default=1)
    parser.add_argument("--replay-only", action="store_true")
    args = parser.parse_args()
    result = run(args.source, args.config, args.output, args.instances, args.replicates, args.replay_only)
    print(json.dumps({"rows": len(result), "valid": sum(r["status"] == "ok" for r in result),
                      "failures": sum(r["status"].startswith("failure:") for r in result)}))
