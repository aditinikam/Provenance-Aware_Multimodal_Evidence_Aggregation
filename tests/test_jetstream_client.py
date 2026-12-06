import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from provenance_pilot.vision.client import HTTPTransport,Session,validate_config,ConfigurationError
from provenance_pilot.vision.protocol import extract,aggregate
from provenance_pilot.vision.run import run,jsonlines
from test_vision import Fake

ROOT=Path(__file__).resolve().parents[1]

def config():
    c=json.loads((ROOT/'configs/jetstream-vision.json').read_text());c['minimum_request_interval_seconds']=.001;c['bootstrap_replicates']=10
    return c

class JetstreamClientTests(unittest.TestCase):
    def test_role_routing_no_gemini_credential_fallback(self):
        c=config();urls=[]
        class Response:
            status=200
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def read(self):return b'{}'
        class Opener:
            def open(self,request,timeout):urls.append(request.full_url);return Response()
        with patch.dict('os.environ',{'JETSTREAM_API_KEY':''}),patch('pathlib.Path.read_text',side_effect=AssertionError('must not read Gemini key')),patch('urllib.request.build_opener',return_value=Opener()):
            transport=HTTPTransport(c)
            for model in (c['worker_model'],c['aggregator_model']):transport({'model':model})
        self.assertEqual(urls,[c['endpoint'],c['aggregation_endpoint']])
        for field,value in [('allocation_confirmed',False),('budget_usd',1),('aggregator_model','other')]:
            with self.assertRaises(ConfigurationError):validate_config({**c,field:value})

    def test_jetstream_matched_pipeline_labels_and_requests(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake=Fake();c=config();status=run(ROOT/'artifacts/transformations',tmp,c,1,transport=fake)
            self.assertEqual(status['valid_outputs'],18)
            self.assertIn('jetstream',status['mode'])
            for request in fake.requests:
                self.assertIn('max_tokens',request)
                if request['model']==c['worker_model']:self.assertNotIn('reasoning_effort',request)
                else:self.assertEqual(request['reasoning_effort'],'low')
            self.assertTrue(all('jetstream' in r['mode'] for r in jsonlines(Path(tmp)/'results.jsonl')))
            before=(Path(tmp)/'results.jsonl').read_bytes();run(ROOT/'artifacts/transformations',tmp,c,1,replay_only=True)
            self.assertEqual(before,(Path(tmp)/'results.jsonl').read_bytes())

if __name__=='__main__':unittest.main()
