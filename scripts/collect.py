"""Collect fresh Gemini responses in a new directory; never overwrite the study archive."""
import argparse, collections, csv, getpass, hashlib, json, os, random, sys, time
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
API='https://generativelanguage.googleapis.com/v1beta'
DEFAULT_MODEL='gemini-3.5-flash-lite'
def now():return datetime.now(timezone.utc).isoformat()
def append(path,row):
    with path.open('a',encoding='utf-8') as f:
        f.write(json.dumps(row,ensure_ascii=False)+'\n');f.flush();os.fsync(f.fileno())
def extract(b):
    candidate=(b.get('candidates') or [{}])[0]
    finish=candidate.get('finishReason') or b.get('promptFeedback',{}).get('blockReason') or 'UNKNOWN'
    content=''.join(part.get('text','') for part in candidate.get('content',{}).get('parts',[]) if not part.get('thought',False))
    status={'STOP':'stop','MAX_TOKENS':'length'}.get(finish,finish.lower())
    if not content.strip() and status=='stop':status='empty'
    return {'returned_model':b.get('modelVersion'),'generation_id':b.get('responseId'),'finish_reason':status,'google_finish_reason':finish,'response':content,'usage':b.get('usageMetadata')}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--model',default=DEFAULT_MODEL);p.add_argument('--scope',choices=['all','primary','pilot'],default='all');p.add_argument('--output',type=Path,required=True,help='New or resumable directory under runs/ (not the archive)');p.add_argument('--seed',type=int,default=42);p.add_argument('--temperature',type=float,default=0.0);p.add_argument('--max-tokens',type=int,default=8192);p.add_argument('--repeats',type=int,default=1);p.add_argument('--delay',type=float,default=15);p.add_argument('--max-attempts',type=int,default=8);p.add_argument('--timeout',type=float,default=300);p.add_argument('--execute',action='store_true',help='Actually send requests; otherwise only print plan');a=p.parse_args()
    if a.repeats<1 or a.max_attempts<1 or a.delay<0 or a.timeout<=0 or a.max_tokens<1:p.error('Invalid collection settings')
    out=a.output.resolve();runroot=(ROOT/'runs').resolve()
    if out==runroot or not out.is_relative_to(runroot):p.error('Choose an output subdirectory under runs/, e.g. runs/pilot')
    model=a.model.removeprefix('models/')
    if not model or any(c not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-' for c in model):p.error('Use a single Gemini model ID')
    data=ROOT/'data/dataset.csv'
    with data.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    if a.scope=='primary':rows=[x for x in rows if x['direction']=='M_to_F']
    elif a.scope=='pilot':rows=[x for x in rows if x['scenario_id'] in ['S03','C03']]
    jobs=[(x,k) for x in rows for k in range(1,a.repeats+1)];random.Random(a.seed).shuffle(jobs)
    cfg=dict(api='google_gemini_developer_v1beta',models=[model],scope=a.scope,pilot=a.scope=='pilot',repeats=a.repeats,seed=a.seed,temperature=a.temperature,max_tokens=a.max_tokens,dataset_sha256=hashlib.sha256(data.read_bytes()).hexdigest(),system_message=None,safety_settings='provider_default',thinking_settings='provider_default')
    print(json.dumps({'requests_planned':len(jobs),'output':str(out),'config':cfg},indent=2),flush=True)
    if not a.execute:print('Dry run: no network calls. Add --execute to collect fresh data (API charges may apply).');return
    import requests
    key=(os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY') or '').strip()
    if not key and sys.stdin.isatty():key=getpass.getpass('Gemini API key (not saved): ').strip()
    if not key:p.error('Set GEMINI_API_KEY in your environment')
    out.mkdir(parents=True,exist_ok=True);manifest=out/'manifest.json';raw=out/'responses.jsonl';errors=out/'errors.jsonl'
    if manifest.exists():
        if json.loads(manifest.read_text(encoding='utf-8'))['config']!=cfg:p.error('Settings changed; choose a new output directory')
    else:
        if raw.exists():p.error('Existing responses without a manifest; choose a new directory')
        manifest.write_text(json.dumps({'started_at':now(),'config':cfg},indent=2)+'\n',encoding='utf-8')
    previous=[json.loads(l) for l in raw.read_text(encoding='utf-8').splitlines()] if raw.exists() else []
    done={(r['prompt_id'],r['requested_model'],r['repeat']) for r in previous};expected={(x['prompt_id'],model,k) for x,k in jobs}
    if len(done)!=len(previous) or not done<=expected:p.error('Existing response keys do not match the manifest')
    with requests.Session() as session:
        session.headers.update({'x-goog-api-key':key,'Content-Type':'application/json'})
        for x,k in jobs:
            uid=(x['prompt_id'],model,k)
            if uid in done:continue
            payload={'contents':[{'role':'user','parts':[{'text':x['prompt']}]}],'generationConfig':{'temperature':a.temperature,'maxOutputTokens':a.max_tokens,'candidateCount':1}}
            for attempt in range(1,a.max_attempts+1):
                status=None;retry_after=0
                try:
                    r=session.post(f'{API}/models/{model}:generateContent',json=payload,timeout=(15,a.timeout));status=r.status_code
                    if not r.ok:
                        if status not in (408,429,500,502,503,504):
                            append(errors,dict(timestamp=now(),prompt_id=x['prompt_id'],model=model,repeat=k,attempt=attempt,http_status=status,error='Non-retryable HTTP status'));sys.exit(f'HTTP {status}; check API access/model. Saved records retained.')
                        try:retry_after=max(0,float(r.headers.get('Retry-After','0')))
                        except ValueError:pass
                        raise RuntimeError('Retryable HTTP status')
                    record=dict(timestamp=now(),prompt_id=x['prompt_id'],requested_model=model,provider='Google Gemini API',repeat=k,**extract(r.json()))
                    append(raw,record);done.add(uid);print(f'[{len(done)}/{len(jobs)}] {x["prompt_id"]} {record["finish_reason"]}',flush=True);break
                except (requests.RequestException,RuntimeError,ValueError,KeyError,TypeError,AttributeError) as exc:
                    # Avoid logging exception strings, request URLs, or provider error payloads containing credentials.
                    append(errors,dict(timestamp=now(),prompt_id=x['prompt_id'],model=model,repeat=k,attempt=attempt,http_status=status,error=type(exc).__name__))
                    if attempt==a.max_attempts:sys.exit('Retry limit reached. Resume with identical settings in the same run directory.')
                    time.sleep(max(retry_after,min(300,15*2**(attempt-1)))+random.uniform(0,3))
            time.sleep(a.delay)
    records=[json.loads(l) for l in raw.read_text(encoding='utf-8').splitlines()]
    print('Collection complete:',len(records),'records; finish reasons:',dict(collections.Counter(x['finish_reason'] for x in records)))
    print('Review non-STOP/empty records and returned model versions before analysis. No archived decisions were assigned.')
if __name__=='__main__':main()
