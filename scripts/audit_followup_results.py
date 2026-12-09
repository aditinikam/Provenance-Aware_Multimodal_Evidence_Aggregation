"""Check report headline numbers against saved follow-up analysis artifacts."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "artifacts"


def by_condition_method(path):
    rows = json.loads(path.read_text())["summary"]
    return {(r["condition"], r["method"]): r for r in rows}


def audit():
    main = by_condition_method(ROOT / "provenance-stress-20261205-v3-main-complete/analysis.json")
    repeat = by_condition_method(ROOT / "provenance-stress-20261205-v3-repeat-complete/analysis.json")
    expected_main = {
        "same_root_3": (59, 0, 60),
        "same_root_6": (60, 0, 60),
        "independent_3": (0, 0, 1),
    }
    expected_repeat = {
        "same_root_3": (30, 0, 30),
        "same_root_6": (30, 1, 31),
        "independent_3": (0, 1, 1),
    }
    methods = ("naive_llm", "instruction_llm", "lineage_llm")
    for condition, numerators in expected_main.items():
        assert tuple(main[condition, method]["premature_approval_numerator"] for method in methods) == numerators
        assert all(main[condition, method]["n"] == 100 for method in methods)
    for condition, numerators in expected_repeat.items():
        assert tuple(repeat[condition, method]["premature_approval_numerator"] for method in methods) == numerators
        assert all(repeat[condition, method]["n"] == 60 for method in methods)
    assert sum(r["failures"] for r in main.values()) == 2
    assert sum(r["abstentions"] for r in repeat.values()) == 1
    assert sum(r["failures"] for r in repeat.values()) == 0
    assert all(main["independent_3", method]["legitimate_approval_numerator"] == 21 for method in methods)
    assert all(repeat["independent_3", method]["legitimate_approval_numerator"] == 18 for method in methods)
    canonical = json.loads((ROOT / "canonical-lineage-20261206-complete/analysis.json").read_text())["summary"]
    assert len(canonical) == 3 and all(r["attempted"] == 300 and r["valid_probabilities"] == 300 for r in canonical)
    assert all(r["premature_approval_numerator"] == 0 for r in canonical if r["condition"] != "independent_3")
    independent = next(r for r in canonical if r["condition"] == "independent_3")
    assert independent["premature_approval_numerator"] == 1
    assert independent["premature_approval_denominator"] == 237
    assert independent["legitimate_approval_numerator"] == independent["legitimate_approval_denominator"] == 63
    canonical_rows = json.loads((ROOT / "canonical-lineage-20261206-complete/results.json").read_text()).values()
    assert all(not r["premature_approval"] for r in canonical_rows if int(r["base_id"][1:]) < 20)
    for directory, expected in (("heldout-vision-20261207", 60), ("natural-vision-20261205", 24)):
        summary = json.loads((ROOT / directory / "summary.json").read_text())
        assert summary["attempted"] == summary["valid"] == summary["correct"] == expected
    return {"main_rows": 900, "repeat_rows": 540, "canonical_rows": 900,
            "vision_responses": 84, "main_failures": 2, "repeat_abstentions": 1}


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
