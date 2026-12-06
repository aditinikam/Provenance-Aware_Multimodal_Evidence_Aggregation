import base64
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('probe',ROOT/'scripts/jetstream_image_probe.py')
probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)
CARDS=[ROOT/'artifacts/transformations/evidence'/f'{name}-png.png' for name in ('b000-a0','b004-a0')]

class JetstreamProbeTests(unittest.TestCase):
    def test_two_images_only_no_label_or_filename_in_requests(self):
        requests=[]
        def send(body):
            observed=len(requests);requests.append(body)
            return {'http_status':200,'body':json.dumps({'choices':[{'finish_reason':'stop','message':{'content':str(observed)}}]})}
        with tempfile.TemporaryDirectory() as tmp:
            result=probe.run(CARDS,Path(tmp)/'probe',send)
            self.assertTrue(result['image_capability_verified'])
            self.assertEqual(len(requests),2)
            for body,path in zip(requests,CARDS):
                parts=body['messages'][0]['content']
                self.assertEqual(parts[0],{'type':'text','text':probe.PROMPT})
                self.assertEqual(base64.b64decode(parts[1]['image_url']['url'].split(',',1)[1]),path.read_bytes())
                for forbidden in ('expected','fixture_reading',path.name):self.assertNotIn(forbidden,json.dumps(body))

    def test_failure_stops_and_wrong_digit_does_not_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            calls=[]
            def deny(body):calls.append(body);return {'http_status':401,'body':'denied'}
            result=probe.run(CARDS,Path(tmp)/'probe',deny)
            self.assertFalse(result['image_capability_verified']);self.assertEqual(len(calls),1)
            self.assertEqual(result['results'][1]['status'],'not_attempted')
        with tempfile.TemporaryDirectory() as tmp:
            raw={'http_status':200,'body':json.dumps({'choices':[{'finish_reason':'stop','message':{'content':'0'}}]})}
            result=probe.run(CARDS,Path(tmp)/'probe',lambda body:raw)
            self.assertFalse(result['image_capability_verified']);self.assertEqual(result['correct'],1)

if __name__=='__main__':unittest.main()
