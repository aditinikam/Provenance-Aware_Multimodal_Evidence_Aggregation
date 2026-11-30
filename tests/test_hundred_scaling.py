import json
import tempfile
import unittest
from pathlib import Path
from provenance_pilot.data import generate
from provenance_pilot.checkpoint import read_json,verify_tree
from provenance_pilot.vision.run import load_source,run
from test_jetstream_client import Fake,config

ROOT=Path(__file__).resolve().parents[1]

class HundredScalingTests(unittest.TestCase):
    def test_odd_balancing_and_pairing(self):
        base={'seed':901,'instances':11,'prior':.5,'q':.75,'threshold':.9,'workers':3}
        _,_,truth,cases=generate(base)
        states=[c['y'] for c in cases if c['condition']=='single']
        self.assertEqual(sorted((states.count(0),states.count(1))),[5,6])
        self.assertEqual(len(truth),33)
        self.assertEqual({c['base_id'] for c in cases}, {f'b{i:03d}' for i in range(11)})

    def test_fresh_source_full_coverage(self):
        source=ROOT/'artifacts/evaluation-100-source'
        verify_tree(source,read_json(source/'manifest.json'))
        reg,index,payloads,jobs,_=load_source(source)
        self.assertEqual(len(jobs),600)
        self.assertEqual(len({j['base_id'] for j in jobs}),100)
        self.assertEqual(len(read_json(source/'contact_sheets.json')['pages']),10)
        for job in jobs:
            for eid in job['artifact_ids']:
                self.assertIn(eid,index)
                self.assertEqual(len(reg.validate(eid)),1)
        self.assertNotEqual(read_json(source/'config.json')['seed'],562)

    def test_new_source_two_instance_gate_and_replay(self):
        source=ROOT/'artifacts/evaluation-100-source'
        with tempfile.TemporaryDirectory() as tmp:
            fake=Fake();c=config();status=run(source,tmp,c,2,transport=fake)
            self.assertEqual(status['scheduled_evaluations'],36)
            self.assertEqual(status['attempted_evaluations'],36)
            first=(Path(tmp)/'manifest.json').read_bytes()
            run(source,tmp,c,2,replay_only=True)
            self.assertEqual(first,(Path(tmp)/'manifest.json').read_bytes())
            self.assertEqual(len(fake.requests),58)

if __name__=='__main__':unittest.main()
