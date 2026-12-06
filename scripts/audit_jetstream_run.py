"""Read-only audit of saved real-model outputs and the two-instance prefix."""
import json
import hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def read(p):return json.loads(p.read_text())
def lines(p):return [json.loads(s) for s in p.read_text().splitlines()]
def sha(b):return hashlib.sha256(b).hexdigest()

def audit():
    root=ROOT/'artifacts/jetstream-pilot';prefix=ROOT/'artifacts/jetstream-two-instance'
    manifest=read(root/'manifest.json')
    assert all(sha((root/k).read_bytes())==h for k,h in manifest.items())
    rows=lines(root/'results.jsonl');old=lines(prefix/'results.jsonl')
    assert rows[:len(old)]==old,'initial results changed'
    assert len(rows)==180 and len({(r['base_id'],r['condition'],r['method']) for r in rows})==180
    for base in {r['base_id'] for r in rows}:
        for condition in {r['condition'] for r in rows}:
            sub=[r for r in rows if r['base_id']==base and r['condition']==condition]
            assert len(sub)==3
            assert len({tuple(r['worker_call_ids']) for r in sub})==1
            assert len({tuple(r['payload_hashes']) for r in sub})==1
    provenance={r['evidence_id']:r for r in lines(root/'provenance.jsonl')}
    derived=[r for r in provenance.values() if r['operation']=='model_image_to_structured_record']
    assert len(derived)==10
    for node in derived:
        assert node['root_ids']==provenance[node['parent_ids'][0]]['root_ids']
        assert node['parent_ids']==[node['root_ids'][0]+'-crop']
    truth=read(ROOT/'artifacts/transformations/evaluator_truth.json')
    extraction=lines(root/'extraction_evaluation.jsonl')
    for r in extraction:assert r['expected_observation']==truth['acquisition_values'][r['root_id']]
    responses=[]
    for p in (root/'cache').glob('*.request.json'):
        data=read(p);body=data['request'];serialized=json.dumps(body)
        assert all(word not in serialized for word in ('fixture_reading','oracle_posterior','expected_observation','evaluation_assignments'))
        if data['role']=='worker':
            assert body['model']=='gemma-4-31b-it'
            assert body['messages'][1]['content'][0]['image_url']['url'].startswith('data:image/')
        else:assert body['model']=='gpt-oss-120b'
        responses.append(read(p.with_name(p.name.replace('.request.json','.json'))))
    # Verify actual input-image hashes and structured derivative byte hashes.
    for item in read(root/'evidence_index.json'):
        path=root/item['source_path'] if item['source_path'].startswith('evidence/') else ROOT/item['source_path']
        assert sha(path.read_bytes())==item['sha256']
    for r in rows:
        assert r['probability'] is None or r['call_id']
        if r['probability'] is not None:
            response=read(root/'cache'/(r['call_id']+'.json'))
            assert response['parsed']['probability']==r['probability']
    usage=[r['usage'] for r in responses if r.get('usage')]
    result={'base_instances':10,'result_rows':len(rows),'unique_calls':len(responses),
        'model_records':len(derived),'initial_two_rows_unchanged':True,'all_method_worker_pairings_identical':True,
        'tokens_reported':sum(u.get('total_tokens',0) for u in usage),'calls_with_usage':len(usage),
        'model_call_latency_seconds':sum(r['latency_seconds'] or 0 for r in responses),
        'valid_outputs':sum(r['probability'] is not None for r in rows),
        'failures':sum(r['status'].startswith('failure:') for r in rows),
        'abstentions':sum(r['status'].startswith('abstain:') for r in rows)}
    print(json.dumps(result,indent=2));return result

if __name__=='__main__':audit()
