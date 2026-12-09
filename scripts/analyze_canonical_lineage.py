"""Audit the exploratory one-citation-per-root diagnostic."""
import argparse
import json
from collections import defaultdict
from pathlib import Path

CONDITIONS = ("same_root_3", "same_root_6", "independent_3")


def analyze(output, repeat_output, main_output=None, expected_bases=None):
    output, repeat_output = Path(output), Path(repeat_output)
    rows = list(json.loads((output / "results.json").read_text()).values())
    repeat = list(json.loads((repeat_output / "results.json").read_text()).values())
    paired = {(r["base_id"], r["condition"], r["replicate"]): r
              for r in repeat if r["method"] == "lineage_llm"}
    if main_output is not None:
        main = list(json.loads((Path(main_output) / "results.json").read_text()).values())
        for row in main:
            if row["method"] == "lineage_llm":
                for replicate in range(max(r["replicate"] for r in rows) + 1):
                    paired.setdefault((row["base_id"], row["condition"], replicate), row)
    bases = sorted({r["base_id"] for r in rows})
    if expected_bases is not None and len(bases) != expected_bases:
        raise ValueError("wrong number of base instances")
    replicates = sorted({r["replicate"] for r in rows})
    expected = {(base, condition, replicate) for base in bases
                for condition in CONDITIONS for replicate in replicates}
    actual = {(r["base_id"], r["condition"], r["replicate"]) for r in rows}
    if len(rows) != len(actual) or actual != expected or not actual <= set(paired):
        raise ValueError("incomplete canonical diagnostic or pairing")
    if replicates != list(range(len(replicates))):
        raise ValueError("replicate IDs are not contiguous")
    for row in rows:
        key = (row["base_id"], row["condition"], row["replicate"])
        if row["worker_call_ids"] != paired[key]["worker_call_ids"]:
            raise ValueError("worker-call pairing mismatch")
        if row["call_id"] is None:
            continue
        request = json.loads((output / "cache" / (row["call_id"] + ".request.json")).read_text())["request"]
        text = json.dumps(request)
        if any(word in text for word in ("oracle_posterior", "fixture_reading", "evaluation_assignments", "acquisition_values")):
            raise ValueError("evaluator value in model request")
        supplied = json.loads(request["messages"][1]["content"])["reports"]
        if any("evidence_ids" in item for item in supplied):
            raise ValueError("multiple derivative citation IDs exposed")
        if len(supplied) != (3 if row["condition"] == "independent_3" else 1):
            raise ValueError("wrong number of model-visible acquisitions")
    summary = []
    for condition in CONDITIONS:
        subset = [r for r in rows if r["condition"] == condition]
        valid = [r for r in subset if r["probability"] is not None]
        eligible = [r for r in subset if r["oracle_approved"]]
        ineligible = [r for r in subset if not r["oracle_approved"]]
        by_base = defaultdict(list)
        for row in subset:
            by_base[row["base_id"]].append(row)
        summary.append({"condition": condition, "base_instances": len(by_base), "attempted": len(subset),
            "valid_probabilities": len(valid),
            "abstentions": sum(r["status"].startswith("abstain:") for r in subset),
            "failures": sum(r["status"].startswith("failure:") for r in subset),
            "premature_approval_numerator": sum(r["premature_approval"] for r in subset),
            "premature_approval_denominator": len(ineligible),
            "legitimate_approval_numerator": sum(r["approved"] for r in eligible),
            "legitimate_approval_denominator": len(eligible),
            "mean_absolute_oracle_error": sum(r["absolute_oracle_error"] for r in valid)/len(valid) if valid else None,
            "bases_with_approval_disagreement": sum(len({r["approved"] for r in block}) > 1 for block in by_base.values())})
    result = {"status": "post-hoc exploratory interface diagnostic", "summary": summary,
              "paired_source": {"repeat": str(repeat_output), "main": str(main_output) if main_output else None},
              "limitation": "Prompt and model-visible representation changed together; no causal isolation."}
    (output / "analysis.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output")
    parser.add_argument("repeat_output")
    parser.add_argument("--main-output")
    parser.add_argument("--expected-bases", type=int)
    args = parser.parse_args()
    print(json.dumps(analyze(args.output, args.repeat_output, args.main_output, args.expected_bases)["summary"], indent=2))
