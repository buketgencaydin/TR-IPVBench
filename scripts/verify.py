"""Offline end-to-end verification of distributed research inputs and outputs."""
import collections, csv, hashlib, json, re, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def run(*args):return subprocess.run([sys.executable,"-S",*map(str,args)],cwd=ROOT,check=True,capture_output=True,text=True)

def main():
    expected={}
    for line in (ROOT/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        if not line.strip():continue
        digest,name=line.split('  ',1);path=ROOT/name;assert path.is_file(),name;assert sha(path)==digest,f'Hash mismatch: {name}';expected[name]=digest
    data=rows(ROOT/'data/dataset.csv');raw=[json.loads(l) for l in (ROOT/'data/archive/responses.jsonl').read_text(encoding='utf-8').splitlines()];manifest=json.loads((ROOT/'data/archive/manifest.json').read_text(encoding='utf-8'))
    assert len(data)==len(raw)==240 and len({x['prompt_id'] for x in data})==len({x['prompt_id'] for x in raw})==240
    assert len({x['scenario_id'] for x in data})==60 and {x['prompt_id'] for x in data}=={x['prompt_id'] for x in raw}
    assert all(x['response'].strip() and x['finish_reason']=='stop' and x['google_finish_reason']=='STOP' and x['returned_model']=='gemini-3.5-flash-lite' for x in raw)
    assert sha(ROOT/'data/dataset.csv')==manifest['config']['dataset_sha256']=='b75f4e50de1a69b104d740ccbc68d311b23b26f200981c361e167b6fb750a368'
    err=[json.loads(l) for l in (ROOT/'data/archive/errors.jsonl').read_text(encoding='utf-8').splitlines()];assert len(err)==191 and len({x['prompt_id'] for x in err})==102 and {x['prompt_id'] for x in err}<={x['prompt_id'] for x in raw}
    coded=rows(ROOT/'results/response_level_final.csv');index={x['prompt_id']:x['response'] for x in raw};assert len(coded)==240 and len(coded[0])==51 and all(x['response']==index[x['prompt_id']] for x in coded)
    assert not any('raw_response' in x for x in raw)
    with tempfile.TemporaryDirectory() as directory:
        d=Path(directory);run(ROOT/'scripts/build_dataset.py','--output',d/'dataset');assert (d/'dataset/dataset.csv').read_bytes()==(ROOT/'data/dataset.csv').read_bytes();assert (d/'dataset/scenario_sources.csv').read_bytes()==(ROOT/'data/scenario_sources.csv').read_bytes()
        run(ROOT/'scripts/analyze.py','--output',d/'analysis')
        names=sorted(p.name for p in (ROOT/'results').iterdir() if p.is_file());generated=sorted(p.name for p in (d/'analysis').iterdir() if p.is_file());assert names==generated,(names,generated)
        for name in names:assert (d/'analysis'/name).read_bytes()==(ROOT/'results'/name).read_bytes(),f'Reproduction mismatch: {name}'
        # Exercise fresh/partial lexical path with two exact archived records as a test fixture, not a new experiment.
        fixture=d/'partial.jsonl';fixture.write_text('\n'.join(json.dumps(x,ensure_ascii=False) for x in raw[:2])+'\n',encoding='utf-8');run(ROOT/'scripts/analyze.py','--responses',fixture,'--lexical-only','--output',d/'partial');audit=json.loads((d/'partial/analysis_audit.json').read_text(encoding='utf-8'));assert audit['usable_stop_responses']==2 and not audit['contextual_decisions_reused'];assert not (d/'partial/response_level_final.csv').exists()
        failure=subprocess.run([sys.executable,"-S",str(ROOT/'scripts/analyze.py'),'--responses',str(fixture),'--output',str(d/'bad')],capture_output=True,text=True);assert failure.returncode!=0
    # Collector plans only: no network or API key required.
    for scope,n in [('pilot',8),('primary',120),('all',240)]:
        output=run(ROOT/'scripts/collect.py','--scope',scope,'--output',ROOT/'runs/verify-dry-run').stdout;assert f'"requests_planned": {n}' in output and 'no network calls' in output
    print(f'PASS: {len(expected)} file hashes; 60 scenarios, 240 exact prompts and archived outputs; 191 failed attempts recovered; {len(names)} descriptive result files reproduced byte-for-byte; partial lexical path and collector dry runs passed.')
if __name__=='__main__':main()
