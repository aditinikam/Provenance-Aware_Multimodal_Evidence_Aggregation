"""Audit and summarize the separate opaque-ancestry Jetstream experiment."""
import argparse
import csv
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.run_provenance_stress import CONDITIONS, METHODS

METRICS = ("premature_approval", "incorrect_approval", "legitimate_approval_retention",
           "absolute_oracle_error", "confidence_inflation", "brier", "failure", "latency_seconds")


def percentile(values, fraction):
    if not values:
        return None
    values = sorted(values)
    at = (len(values)-1)*fraction
    lo = int(at)
    hi = min(lo+1, len(values)-1)
    return values[lo] + (at-lo)*(values[hi]-values[lo])


def analyze(directory, bootstrap_seed=20261206, replicates=1000):
    directory = Path(directory)
    saved = json.loads((directory / "results.json").read_text())
    rows = list(saved.values())
    if not rows or len(saved) != len(rows):
        raise ValueError("empty or duplicated results")
    grouped = defaultdict(dict)
    for row in rows:
        row["confidence_inflation"] = (row["probability"] - row["oracle_posterior"]
                                       if row["probability"] is not None else None)
        row["brier"] = ((row["probability"] - row["y"])**2
                        if row["probability"] is not None else None)
        key = (row["base_id"], row["condition"], row["replicate"])
        if row["method"] in grouped[key]:
            raise ValueError("duplicate method row")
        grouped[key][row["method"]] = row
    if any(set(methods) != set(METHODS) for methods in grouped.values()):
        raise ValueError("incomplete matched method set")
    bases = sorted({key[0] for key in grouped})
    replicate_ids = {key[2] for key in grouped}
    expected = {(base, condition, replicate) for base in bases
                for condition in CONDITIONS for replicate in replicate_ids}
    if set(grouped) != expected or replicate_ids != set(range(max(replicate_ids)+1)):
        raise ValueError("incomplete condition/replicate coverage")
    for key, methods in grouped.items():
        if len({tuple(methods[m]["worker_call_ids"]) for m in METHODS}) != 1:
            raise ValueError("worker reports differ across methods")
        def supplied(method):
            call_id = methods[method]["call_id"]
            if call_id is None:
                return None
            request = json.loads((directory / "cache" / (call_id + ".request.json")).read_text())["request"]
            return json.loads(request["messages"][1]["content"])["reports"]
        naive, instruction, lineage = (supplied(method) for method in METHODS)
        if all(x is not None for x in (naive, instruction, lineage)):
            original = sorted((r["observation"], r["description"]) for r in instruction)
            naive_content = sorted((r["observation"], r["description"]) for r in naive)
            lineage_content = sorted((r["observation"], description)
                for r in lineage for description in r.get("interpretations", []))
            if original != naive_content or original != lineage_content:
                raise ValueError("worker observations or descriptions differ across methods")
    for file in (directory / "cache").glob("*.request.json"):
        request = json.loads(file.read_text())["request"]
        serialized = json.dumps(request)
        if any(secret in serialized for secret in ("oracle_posterior", "evaluation_assignments", "acquisition_values", "fixture_reading")):
            raise ValueError("evaluator field in model request")
        if re.search(r"b\d{3}-a\d", serialized):
            raise ValueError("raw acquisition ID in model request")
    for row in rows:
        if row["call_id"]:
            cache = directory / "cache" / (row["call_id"] + ".json")
            if not cache.exists():
                raise ValueError("missing raw response cache")
            record = json.loads(cache.read_text())
            row["usage"] = record.get("usage")
        else:
            row["usage"] = None
    summary = []
    for condition in CONDITIONS:
        for method in METHODS:
            subset = [r for r in rows if r["condition"] == condition and r["method"] == method]
            valid = [r for r in subset if r["probability"] is not None]
            ineligible = [r for r in subset if not r["oracle_approved"]]
            eligible = [r for r in subset if r["oracle_approved"]]
            negatives = [r for r in subset if r["y"] == 0]
            latency = [r["latency_seconds"] for r in subset if r["latency_seconds"] is not None]
            prompt_tokens = [r["usage"]["prompt_tokens"] for r in subset if r["usage"] and "prompt_tokens" in r["usage"]]
            completion_tokens = [r["usage"]["completion_tokens"] for r in subset if r["usage"] and "completion_tokens" in r["usage"]]
            summary.append({"condition": condition, "method": method, "n": len(subset),
                "valid_probabilities": len(valid),
                "abstentions": sum(r["status"].startswith("abstain:") for r in subset),
                "failures": sum(r["status"].startswith("failure:") for r in subset),
                "premature_approval_numerator": sum(r["premature_approval"] for r in subset),
                "premature_approval_denominator": len(ineligible),
                "incorrect_approval_numerator": sum(r["approved"] for r in negatives),
                "incorrect_approval_denominator": len(negatives),
                "legitimate_approval_numerator": sum(r["approved"] for r in eligible),
                "legitimate_approval_denominator": len(eligible),
                "mean_absolute_oracle_error": sum(r["absolute_oracle_error"] for r in valid)/len(valid) if valid else None,
                "mean_signed_confidence_inflation": sum(r["confidence_inflation"] for r in valid)/len(valid) if valid else None,
                "mean_brier": sum(r["brier"] for r in valid)/len(valid) if valid else None,
                "mean_latency_seconds": sum(latency)/len(latency) if latency else None})
            summary[-1].update(total_prompt_tokens=sum(prompt_tokens), total_completion_tokens=sum(completion_tokens),
                               usage_coverage=len(prompt_tokens))
            base_rows = defaultdict(list)
            for row in subset:
                base_rows[row["base_id"]].append(row)
            ranges = [max(v["probability"] for v in block)-min(v["probability"] for v in block)
                      for block in base_rows.values() if all(v["probability"] is not None for v in block)]
            summary[-1].update(base_instances=len(base_rows), bases_with_all_valid_replicates=len(ranges),
                bases_with_approval_disagreement=sum(len({v["approved"] for v in block}) > 1 for block in base_rows.values()),
                bases_with_probability_variation=sum(value > 1e-9 for value in ranges),
                mean_within_base_probability_range=sum(ranges)/len(ranges) if ranges else None)
    by_base = defaultdict(list)
    for key, methods in grouped.items():
        by_base[key[0]].append((key, methods))
    rng = random.Random(bootstrap_seed)
    samples = [[rng.choice(bases) for _ in bases] for _ in range(replicates)]
    comparisons = []
    for condition in CONDITIONS:
        for metric in METRICS:
            def values(base):
                matched = [methods for (key, methods) in by_base[base] if key[1] == condition]
                pairs = []
                for methods in matched:
                    a, b = methods["instruction_llm"], methods["lineage_llm"]
                    if metric == "failure":
                        pairs.append((int(a["status"].startswith("failure:")), int(b["status"].startswith("failure:"))))
                    elif metric == "premature_approval":
                        if not a["oracle_approved"]:
                            pairs.append((int(a[metric]), int(b[metric])))
                    elif metric == "incorrect_approval":
                        if a["y"] == 0:
                            pairs.append((int(a["approved"]), int(b["approved"])))
                    elif metric == "legitimate_approval_retention":
                        if a["oracle_approved"]:
                            pairs.append((int(a["approved"]), int(b["approved"])))
                    elif a[metric] is not None and b[metric] is not None:
                        pairs.append((a[metric], b[metric]))
                return pairs
            per_base = {base: values(base) for base in bases}
            def difference(sample):
                pairs = [pair for base in sample for pair in per_base[base]]
                return sum(a-b for a, b in pairs)/len(pairs) if pairs else None
            estimates = [difference(sample) for sample in samples]
            valid = [v for v in estimates if v is not None]
            comparisons.append({"condition": condition, "metric": metric,
                "direction": "instruction minus lineage", "difference": difference(bases),
                "paired_base_instances": sum(bool(per_base[b]) for b in bases),
                "paired_replicate_rows": sum(len(per_base[b]) for b in bases),
                "ci_lower": percentile(valid, .025), "ci_upper": percentile(valid, .975),
                "undefined_bootstrap_replicates": replicates-len(valid)})
    result = {"design": {"bootstrap_seed": bootstrap_seed, "bootstrap_replicates": replicates,
        "unit": "whole base, retaining its conditions and response replicates",
        "interpretation": "Synthetic cached-worker diagnostics; intervals do not include new vision samples."},
        "summary": summary, "instruction_minus_lineage": comparisons,
        "failure_cases": [{k: r[k] for k in ("base_id", "condition", "replicate", "method", "status", "call_id")}
                          for r in rows if r["status"].startswith("failure:")]}
    (directory / "analysis.json").write_text(json.dumps(result, indent=2) + "\n")
    for name, records in (("summary.csv", summary), ("instruction-minus-lineage.csv", comparisons)):
        with (directory / name).open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
    colors = {"naive_llm": "#d26931", "instruction_llm": "#167d88", "lineage_llm": "#7552a5"}
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="670" viewBox="0 0 1120 670">',
           '<rect width="100%" height="100%" fill="#f8fafb"/>',
           '<g font-family="sans-serif" fill="#19323e">',
           '<text x="35" y="45" font-size="26" font-weight="bold">Opaque-ancestry stress test</text>',
           '<text x="35" y="76" font-size="17">Premature approvals among oracle-ineligible model responses; three replicates per base</text>']
    labels = {"same_root_3": "3 reports, one acquisition", "same_root_6": "6 reports, one acquisition",
              "independent_3": "3 independent acquisitions"}
    for i, condition in enumerate(CONDITIONS):
        top = 115 + i*175
        svg.append(f'<text x="35" y="{top}" font-size="20" font-weight="bold">{labels[condition]}</text>')
        for j, method in enumerate(METHODS):
            row = next(s for s in summary if s["condition"] == condition and s["method"] == method)
            n, d = row["premature_approval_numerator"], row["premature_approval_denominator"]
            y = top + 23 + j*42
            width = round(550*n/d) if d else 0
            svg.append(f'<text x="45" y="{y+18}" font-size="17">{method}</text>')
            svg.append(f'<rect x="250" y="{y}" width="{width}" height="25" fill="{colors[method]}"/>')
            count_label = f"none of {d}" if n == 0 else f"{n} of {d}"
            svg.append(f'<text x="{270+width}" y="{y+19}" font-size="16">{count_label}; valid {row["valid_probabilities"]}/{row["n"]}; failures {row["failures"]}</text>')
    svg.append('<text x="35" y="650" font-size="15">Bars show rates on a common 550-pixel scale. Replicates of one base are dependent; paired intervals resample whole bases.</text></g></svg>')
    (directory / "comparison.svg").write_text("".join(svg))
    from PIL import Image, ImageDraw, ImageFont
    image = Image.new("RGB", (1120, 670), "#f8fafb")
    draw = ImageDraw.Draw(image)
    title_font = ImageFont.load_default(size=27)
    body_font = ImageFont.load_default(size=17)
    draw.text((35, 20), "Opaque-ancestry stress test", font=title_font, fill="#19323e")
    draw.text((35, 63), "Premature approvals among oracle-ineligible responses; replicates share bases", font=body_font, fill="#19323e")
    for i, condition in enumerate(CONDITIONS):
        top = 112 + i*175
        draw.text((35, top), labels[condition], font=title_font, fill="#19323e")
        for j, method in enumerate(METHODS):
            row = next(s for s in summary if s["condition"] == condition and s["method"] == method)
            n, d = row["premature_approval_numerator"], row["premature_approval_denominator"]
            y = top + 38 + j*40
            width = round(490*n/d) if d else 0
            draw.text((45, y), method, font=body_font, fill="#19323e")
            if width:
                draw.rectangle((250, y, 250+width, y+23), fill=colors[method])
            count_label = f"none of {d}" if n == 0 else f"{n} of {d}"
            draw.text((270+width, y), f"{count_label}; valid {row['valid_probabilities']}/{row['n']}; failures {row['failures']}",
                      font=body_font, fill="#19323e")
    draw.text((35, 642), "Rates use a common bar scale. Paired intervals resample whole bases.", font=body_font, fill="#536c74")
    image.save(directory / "comparison.png")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory")
    args = parser.parse_args()
    result = analyze(args.directory)
    print(json.dumps({"rows": sum(s["n"] for s in result["summary"]),
                      "summary_rows": len(result["summary"]), "paired_contrasts": len(result["instruction_minus_lineage"]) }))
