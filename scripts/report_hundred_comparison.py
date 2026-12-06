"""Export the frozen instruction-minus-lineage contrasts from saved outputs."""
import csv
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
METRICS=('premature_approval','legitimate_approval_retention','absolute_confidence_error','failure_rate','aggregator_latency_seconds')

def export(root=ROOT/'artifacts/evaluation-100-real'):
    root=Path(root)
    differences=json.loads((root/'paired_differences.json').read_text())
    summaries=json.loads((root/'summary.json').read_text())
    rows=[]
    for d in differences:
        if (d['method_a'],d['method_b'])!=('instruction_llm','lineage_llm') or d['metric'] not in METRICS:continue
        a=next(s for s in summaries if s['condition']==d['condition'] and s['method']=='instruction_llm')
        b=next(s for s in summaries if s['condition']==d['condition'] and s['method']=='lineage_llm')
        rows.append({k:d[k] for k in ('condition','metric','direction','difference','ci_lower','ci_upper','numerator_a','denominator_a','numerator_b','denominator_b','paired_eligible_bases','bootstrap_undefined_replicates')}
                    |{'instruction_valid_outputs':a['valid_probabilities'],'lineage_valid_outputs':b['valid_probabilities'],
                      'instruction_failures':a['failures'],'lineage_failures':b['failures']})
    assert len(rows)==30
    out=ROOT/'artifacts/evaluation-100-instruction-vs-lineage.csv'
    with out.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    return out
if __name__=='__main__':print(export())
