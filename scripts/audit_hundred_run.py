"""Audit the fresh 100-instance real-model run and retained pilot failures."""
import json
from pathlib import Path
from provenance_pilot.checkpoint import read_json,digest
ROOT=Path(__file__).resolve().parents[1]

def lines(path):return [json.loads(x) for x in path.read_text().splitlines()]

def audit(root=ROOT/'artifacts/evaluation-100-real'):
    root=Path(root);source=ROOT/'artifacts/evaluation-100-source'
    manifest=read_json(root/'manifest.json')
    actual={str(p.relative_to(root)) for p in root.rglob('*') if p.is_file() and p.name not in ('manifest.json','.lock')}
    assert actual==set(manifest)
    assert all(digest((root/name).read_bytes())==h for name,h in manifest.items())
    rows=lines(root/'results.jsonl');status=read_json(root/'run_status.json');extract=read_json(root/'extraction_summary.json')
    assert status['status']=='complete' and status['instances']==100
    assert len(rows)==1800 and len({(r['base_id'],r['condition'],r['method']) for r in rows})==1800
    assert rows[:36]==lines(ROOT/'artifacts/evaluation-100-two-instance/results.jsonl')
    for b in {r['base_id'] for r in rows}:
        for c in {r['condition'] for r in rows}:
            group=[r for r in rows if r['base_id']==b and r['condition']==c]
            assert len(group)==3 and len({tuple(r['worker_call_ids']) for r in group})==1
    provenance={r['evidence_id']:r for r in lines(root/'provenance.jsonl')}
    derivatives=[v for v in provenance.values() if v['operation']=='model_image_to_structured_record']
    assert len(derivatives)==100
    for r in derivatives:assert r['root_ids']==provenance[r['parent_ids'][0]]['root_ids']
    for p in (root/'cache').glob('*.request.json'):
        text=p.read_text()
        assert not any(x in text for x in ('fixture_reading','oracle_posterior','evaluation_assignments','acquisition_values'))
    failures=[r for r in rows if r['status'].startswith('failure:')]
    assert len(failures)==status['failures']
    pilot=lines(ROOT/'artifacts/jetstream-pilot/results.jsonl')
    assert sum(r['status'].startswith('failure:') for r in pilot)==2
    comparison=[r for r in read_json(root/'paired_differences.json') if r['method_a']=='instruction_llm' and r['method_b']=='lineage_llm']
    assert len(comparison)==6*11
    return {'rows':len(rows),'valid':status['valid_outputs'],'failures':len(failures),
        'extraction':extract,'model_derivatives':len(derivatives),'paired_instruction_lineage':len(comparison),
        'pilot_failures_retained':2,'failure_cases':[(r['base_id'],r['condition'],r['method'],r['status']) for r in failures]}

if __name__=='__main__':print(json.dumps(audit(),indent=2))
