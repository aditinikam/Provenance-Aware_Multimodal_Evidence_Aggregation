"""Evaluate a trusted-root Bayesian baseline on saved real worker reports.

The estimator receives only worker observations and trusted provenance. Oracle
values are read later, solely for evaluation. No model calls are made.
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from provenance_pilot.core import Evidence, Registry, ProvenanceError, posterior
from provenance_pilot.checkpoint import digest


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line]


def estimate(report_ids, worker_call_ids, workers, registry, prior, reliability):
    if len(report_ids) != len(worker_call_ids):
        raise ValueError("report and call counts differ")
    groups = {}
    try:
        for evidence_id, call_id in zip(report_ids, worker_call_ids):
            roots = registry.validate(evidence_id)
            if len(roots) != 1:
                return None, "abstain: multiple acquisition roots"
            report = workers.get(call_id)
            if report is None or report["evidence_id"] != evidence_id:
                return None, "failure: missing or mismatched worker report"
            if report["status"] != "ok" or type(report["observation"]) is not int or report["observation"] not in (0, 1):
                return None, "abstain: unresolved worker observation"
            groups.setdefault(next(iter(roots)), set()).add(report["observation"])
    except ProvenanceError as exc:
        return None, "abstain: " + str(exc)
    if any(len(values) != 1 for values in groups.values()):
        return None, "abstain: conflicting interpretations"
    values = [next(iter(groups[root])) for root in sorted(groups)]
    return posterior(values, prior, reliability), "ok"


def run(source, output, prior=0.5, reliability=0.75, threshold=0.9):
    source = Path(source)
    manifest = json.loads((source / "manifest.json").read_text())
    actual = {str(p.relative_to(source)) for p in source.rglob("*")
              if p.is_file() and p.name not in ("manifest.json", ".lock")}
    if actual != set(manifest) or any(digest((source / name).read_bytes()) != checksum
                                      for name, checksum in manifest.items()):
        raise ValueError("source artifact inventory or hash mismatch")
    workers = {r["call_id"]: r for r in read_jsonl(source / "worker_reports.jsonl")}
    registry = Registry()
    for row in read_jsonl(source / "provenance.jsonl"):
        node = Evidence(row["evidence_id"], tuple(row["root_ids"]), tuple(row["parent_ids"]),
                        row["operation"], row["modality"], row.get("parameters", {}))
        registry.nodes[node.evidence_id] = node
    rows = read_jsonl(source / "results.jsonl")
    # Every method uses the same cached worker reports. One row per base/condition
    # avoids turning the three method copies into three observations.
    jobs = {(r["base_id"], r["condition"]): r for r in rows if r["method"] == "instruction_llm"}
    expected = {(r["base_id"], r["condition"]) for r in rows}
    if set(jobs) != expected:
        raise ValueError("incomplete base/condition coverage")
    output_rows = []
    for (base, condition), row in sorted(jobs.items()):
        probability, status = estimate(row["report_ids"], row["worker_call_ids"], workers, registry, prior, reliability)
        oracle = row["oracle_posterior"]
        approved = probability is not None and probability >= threshold
        output_rows.append({"base_id": base, "condition": condition, "method": "deterministic_lineage",
            "status": status, "probability": probability, "approved": approved,
            "oracle_posterior": oracle, "oracle_approved": row["oracle_approved"], "y": row["y"],
            "premature_approval": approved and not row["oracle_approved"],
            "absolute_oracle_error": abs(probability - oracle) if probability is not None else None,
            "report_ids": row["report_ids"], "worker_call_ids": row["worker_call_ids"]})
    summaries = []
    for condition in sorted({r["condition"] for r in output_rows}):
        subset = [r for r in output_rows if r["condition"] == condition]
        valid = [r for r in subset if r["probability"] is not None]
        ineligible = [r for r in subset if not r["oracle_approved"]]
        eligible = [r for r in subset if r["oracle_approved"]]
        summaries.append({"condition": condition, "n": len(subset), "valid": len(valid),
            "abstentions": sum(r["status"].startswith("abstain:") for r in subset),
            "failures": sum(r["status"].startswith("failure:") for r in subset),
            "premature_approval_numerator": sum(r["premature_approval"] for r in subset),
            "premature_approval_denominator": len(ineligible),
            "legitimate_approval_numerator": sum(r["approved"] for r in eligible),
            "legitimate_approval_denominator": len(eligible),
            "mean_absolute_oracle_error": sum(r["absolute_oracle_error"] for r in valid) / len(valid) if valid else None})
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    (output / "results.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in output_rows))
    (output / "summary.json").write_text(json.dumps(summaries, indent=2) + "\n")
    (output / "design.json").write_text(json.dumps({"source": str(source), "prior": prior,
        "reliability": reliability, "threshold": threshold,
        "interpretation": "Deterministic diagnostic on cached model observations; no new perception or model sampling."}, indent=2) + "\n")
    return summaries


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="artifacts/evaluation-100-real")
    parser.add_argument("--output", default="artifacts/evaluation-100-deterministic")
    args = parser.parse_args()
    print(json.dumps(run(args.source, args.output), indent=2))
