import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.run_provenance_stress import load, prepare, run, selected

ROOT = Path(__file__).resolve().parents[1]


class Fake:
    def __init__(self):
        self.requests = []

    def __call__(self, body):
        self.requests.append(body)
        reports = json.loads(body["messages"][1]["content"])["reports"]
        citations = [r.get("evidence_id", r.get("evidence_ids", [None])[0]) for r in reports]
        obj = {"probability": .75, "citations": citations, "abstain": False}
        return {"http_status": 200, "body": json.dumps({"model": "FAKE_TEST_ONLY",
            "usage": {"prompt_tokens": 50, "completion_tokens": 20},
            "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(obj)}}]})}


class ProvenanceStressTests(unittest.TestCase):
    def test_opaque_ids_and_shared_worker_reports(self):
        registry, by_call, by_evidence, baseline = load(ROOT / "artifacts/evaluation-100-real")
        reports, _ = selected("b000", "same_root_6", by_call, by_evidence, baseline)
        self.assertEqual(len(reports), 6)
        instruction, status, ids = prepare("b000", "same_root_6", "instruction_llm", 20261205, registry, reports)
        lineage, _, lineage_ids = prepare("b000", "same_root_6", "lineage_llm", 20261205, registry, reports)
        self.assertEqual(status, "ok")
        self.assertEqual(ids, lineage_ids)
        self.assertEqual(len(lineage["reports"]), 1)
        self.assertEqual(lineage["reports"][0]["interpretations"], [r["description"] for r in reports])
        independent, _ = selected("b000", "independent_3", by_call, by_evidence, baseline)
        independent_lineage, _, _ = prepare("b000", "independent_3", "lineage_llm", 20261205, registry, independent)
        self.assertEqual(len(independent_lineage["reports"]), 3)
        self.assertTrue(all("b000" not in json.dumps(item) for item in instruction["reports"]))
        self.assertTrue(all("b000" not in json.dumps(item) for item in instruction["ancestry_graph"]))
        self.assertFalse(any("oracle" in json.dumps(item) or '"y"' in json.dumps(item) for item in instruction["reports"]))

    def test_fake_run_replay_and_coverage(self):
        config = json.loads((ROOT / "configs/jetstream-vision.json").read_text())
        config["minimum_request_interval_seconds"] = .001
        with tempfile.TemporaryDirectory() as tmp:
            fake = Fake()
            rows = run(ROOT / "artifacts/evaluation-100-real", config, tmp, 1, transport=fake)
            self.assertEqual(len(rows), 9)
            self.assertEqual(len(fake.requests), 9)
            self.assertTrue(all(r["status"] == "ok" for r in rows))
            replay = run(ROOT / "artifacts/evaluation-100-real", config, tmp, 1, replay_only=True)
            self.assertEqual(rows, replay)
            self.assertEqual(len(fake.requests), 9)
            for request in fake.requests:
                text = json.dumps(request)
                self.assertNotIn("oracle_posterior", text)
                self.assertNotIn("evaluation_assignments", text)
                self.assertNotIn("fixture_reading", text)

    def test_graph_bytes_stable_across_python_hash_seeds(self):
        code = ("import json; from scripts.run_provenance_stress import load,selected,prepare; "
                "r,c,e,b=load('artifacts/evaluation-100-real'); "
                "reports,_=selected('b000','same_root_6',c,e,b); "
                "print(json.dumps(prepare('b000','same_root_6','instruction_llm',20261205,r,reports)[0],sort_keys=True))")
        outputs = []
        for seed in ("1", "2"):
            env = {**os.environ, "PYTHONHASHSEED": seed}
            outputs.append(subprocess.check_output([sys.executable, "-c", code], cwd=ROOT, env=env))
        self.assertEqual(outputs[0], outputs[1])


if __name__ == "__main__":
    unittest.main()
