"""Two-card image capability check. Standard library only; suitable for lab VM.

Expected values stay in evaluator.json. Actual requests contain only the fixed
prompt and an inline PNG. No model-list response counts as image support.
"""
import argparse
import base64
import hashlib
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

PROMPT='Read the digit displayed in the image. Return only 0 or 1.'
BASE='https://llm.jetstream-cloud.org/gemma-4-31b-it/v1/'
MODEL='gemma-4-31b-it'


def request_body(png):
    if not png.startswith(b'\x89PNG\r\n\x1a\n'):
        raise ValueError('input must be actual PNG bytes')
    return {'model':MODEL,'messages':[{'role':'user','content':[
        {'type':'text','text':PROMPT},
        {'type':'image_url','image_url':{'url':'data:image/png;base64,'+base64.b64encode(png).decode()}}]}],
        'max_tokens':256,'temperature':0,'stream':False}


def send(body):
    request=urllib.request.Request(BASE+'chat/completions',data=json.dumps(body).encode(),
        headers={'Content-Type':'application/json'},method='POST')
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs):return None
    try:
        with urllib.request.build_opener(NoRedirect).open(request,timeout=90) as response:
            return {'http_status':response.status,'body':response.read().decode()}
    except urllib.error.HTTPError as exc:
        return {'http_status':exc.code,'body':exc.read().decode(errors='replace')}


def interpret(raw):
    if raw['http_status']!=200:return None,'http_'+str(raw['http_status'])
    try:
        response=json.loads(raw['body']);choice=response['choices'][0]
        text=choice['message']['content']
        if choice['finish_reason']!='stop' or not isinstance(text,str) or text.strip() not in ('0','1'):
            return None,'invalid_or_incomplete_response'
        return int(text.strip()),'ok'
    except (ValueError,KeyError,TypeError,IndexError):return None,'invalid_response_schema'


def save(path,data):
    path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')


def run(cards,output,transport=send):
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    # Read both before any request; validation/expected labels never enter request_body.
    images=[Path(p).read_bytes() for p in cards]
    bodies=[request_body(p) for p in images]
    evaluator=[{'case_id':f'probe-{i}','expected':i,'source_filename':Path(cards[i]).name,
        'image_sha256':hashlib.sha256(images[i]).hexdigest()} for i in range(2)]
    save(output/'evaluator.json',evaluator)
    save(output/'protocol.json',{'endpoint':BASE,'model':MODEL,'prompt':PROMPT,'planned_requests':2,
        'retries':0,'paid_fallback':False,'purpose':'capability check, not held-out performance evaluation'})
    rows=[];stop=None
    for i,body in enumerate(bodies):
        if stop:
            rows.append({'case_id':f'probe-{i}','status':'not_attempted','reason':stop,'correct':None});continue
        save(output/f'request-{i}.json',body)
        start=time.monotonic()
        try:
            raw=transport(body);observed,status=interpret(raw)
            save(output/f'response-{i}.json',raw)
            if raw['http_status']!=200:stop=status
        except (OSError,ValueError) as exc:
            observed=None;status=type(exc).__name__;stop=status
            save(output/f'response-{i}.json',{'error_type':status,'outcome':'unknown; not automatically retried'})
        rows.append({'case_id':f'probe-{i}','status':status,'observed':observed,
                     'correct':observed==i if observed is not None else None,'latency_seconds':time.monotonic()-start})
        save(output/'results.json',rows)
    passed=all(r.get('correct') is True for r in rows)
    summary={'status':'passed' if passed else 'not_passed','image_capability_verified':passed,
        'correct':sum(r.get('correct') is True for r in rows),'planned':2,'results':rows,
        'next_step':'test transformed images and structured output before pilot' if passed else 'do not run batch; review access/model/response failure'}
    save(output/'summary.json',summary)
    save(output/'manifest.json',{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in output.iterdir() if p.is_file()})
    return summary


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--zero-card',required=True);p.add_argument('--one-card',required=True);p.add_argument('--output',required=True)
    a=p.parse_args();print(json.dumps(run([a.zero_card,a.one_card],a.output),indent=2))
