import json
import tempfile
import unittest
from pathlib import Path

from scripts.generate_heldout_glyphs import generate
from scripts.run_heldout_vision import run, evaluate

ROOT = Path(__file__).resolve().parents[1]


class HeldoutVisionTests(unittest.TestCase):
    def test_generation_and_truth_separation(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source"
            generate(source, 5)
            manifest = json.loads((source / "manifest.json").read_text())
            labels = json.loads((source / "evaluator_labels.json").read_text())
            self.assertEqual(len(manifest["images"]), 5)
            self.assertLessEqual(abs(sum(r["expected_observation"] for r in labels)*2-5), 1)
            self.assertNotIn("expected_observation", json.dumps(manifest))

    def test_fake_model_cache_and_evaluation(self):
        config = json.loads((ROOT / "configs/jetstream-vision.json").read_text())
        config["minimum_request_interval_seconds"] = .001
        with tempfile.TemporaryDirectory() as tmp:
            source, output = Path(tmp) / "source", Path(tmp) / "output"
            generate(source, 3)
            calls = []
            def fake(body):
                calls.append(body)
                obj = {"observation": 1, "description": "test-only", "abstain": False}
                return {"http_status": 200, "body": json.dumps({"model": "FAKE_TEST_ONLY",
                    "usage": {"prompt_tokens": 30, "completion_tokens": 15},
                    "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(obj)}}]})}
            first = run(source, config, output, 2, 2, transport=fake)
            self.assertEqual(len(first), 4)
            self.assertEqual(first, run(source, config, output, 2, 2, replay_only=True))
            self.assertEqual(len(calls), 4)
            self.assertTrue(all("expected_observation" not in json.dumps(c) for c in calls))
            self.assertEqual(evaluate(source, output)["attempted"], 4)


if __name__ == "__main__":
    unittest.main()
