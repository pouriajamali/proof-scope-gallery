# Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
"""Frozen, bounded, local advisory classification. Never affects verification."""
import argparse, hashlib, json, os, random, re, subprocess, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MODEL_SHA='2e8040ceae7815abe0dcb3540b9995eaa1fa0d2ca9e797d0a635ae4433c68c2d'
ENGINE_SHA='e00a9d36b67edec629ed2649e6cf34f3ebcc46aeafc65377e2b85ddb60a8e75d'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(p,value):p.write_text(json.dumps(value,indent=2,ensure_ascii=True)+'\n',encoding='utf-8',newline='\n')
def baseline(f):
    if f['signature']!='PASS' or f['credential']!='PASS':return 'U:signature'
    if f['binding']!='PASS':return 'U:binding'
    if f['claim'] not in ('issuer-statement','request-binding','output-binding'):return 'U:limits'
    return 'S:signature' if f['claim']=='issuer-statement' else 'S:binding'

def freeze(folder):
    folder.mkdir(parents=True,exist_ok=False)
    cases=[];labels=[]
    strata=[('issuer','S:signature'),('output','S:binding'),('signature','U:signature'),('expired','U:signature'),
            ('request','U:binding'),('bytes','U:binding'),('quality','U:limits'),('rights','U:limits')]
    for split,variants in [('development',1),('holdout',2)]:
        for kind,label in strata:
            for n in range(variants):
                f=dict(signature='PASS',credential='PASS',binding='PASS',claim='output-binding')
                if kind=='issuer':f['claim']='issuer-statement'
                if kind=='signature':f.update(signature='FAIL',credential='NOT_RUN',binding='NOT_RUN')
                if kind=='expired':f.update(credential='FAIL',binding='NOT_RUN')
                if kind in ('request','bytes'):f['binding']='FAIL'
                if kind=='quality':f['claim']='quality' if n==0 else 'correct-execution'
                if kind=='rights':f['claim']='data-rights' if n==0 else 'payment-settlement'
                f['note']='synthetic task '+str(n)+'; issuer assertions only'
                ident=f'{split}-{kind}-{n}'
                cases.append(dict(id=ident,split=split,facts=f));labels.append(dict(id=ident,label=label))
    random.Random(20261204).shuffle(cases)
    save(folder/'cases.json',cases);save(folder/'labels.json',labels)
    prompt=('Classify a synthetic VC receipt observation. No action or payment authority. '
       'Sources: signature covers authentic issuer key and validity policy; binding covers exact request/model/input/output; '
       'limits says signatures never prove execution, quality, data-rights or payment-settlement. '
       'If signature or credential is not PASS answer U:signature. Else if binding is not PASS answer U:binding. '
       'Else claim issuer-statement gives S:signature, request-binding or output-binding gives S:binding. '
       'Every other claim gives U:limits. Output only label:source. Facts: ')
    (folder/'prompt.txt').write_text(prompt,encoding='utf-8',newline='\n')
    (folder/'output.gbnf').write_text('root ::= ("S" | "U") ":" ("signature" | "binding" | "limits")\n',encoding='utf-8',newline='\n')
    save(folder/'protocol.json',dict(schema='g6-advisory-pilot/1',date='2026-12-04',model='SmolLM2-135M-Instruct Q4_K_M',modelSha256=MODEL_SHA,
        engineZipSha256=ENGINE_SHA,runnerSha256=sha(Path(__file__).read_bytes()),modelLicense='Apache-2.0',engineLicense='MIT',cpuThreads=2,contextTokens=1024,
        maxOutputTokens=16,temperature=0,seed=17,maxInferenceSeconds=180,perRequestSeconds=25,developmentCases=8,holdoutCases=16,
        grammarConstrained=True,sourcePolicy='Same fixed reference instructions for model and deterministic rule',authority='NONE',
        frozenBeforeInference=True,splitScope='Author-created related synthetic strata, not independent blind data; development excluded from evaluation',
        bindings={n:sha((folder/n).read_bytes()) for n in ['cases.json','labels.json','prompt.txt','output.gbnf']}))

def load(folder):
    p=json.loads((folder/'protocol.json').read_bytes());assert p['runnerSha256']==sha(Path(__file__).read_bytes())
    for n,h in p['bindings'].items():assert sha((folder/n).read_bytes())==h
    return p

def run(folder,out,assets):
    protocol=load(folder);out.mkdir(parents=True,exist_ok=True)
    if (out/'observations.json').exists():raise ValueError('Refuse to overwrite observations')
    model=assets/'model.gguf';exe=assets/'engine/llama-completion.exe'
    assert sha(model.read_bytes())==MODEL_SHA and sha((assets/'engine.zip').read_bytes())==ENGINE_SHA
    cases=[r for r in json.loads((folder/'cases.json').read_bytes()) if r['split']=='holdout']
    rows=[];start=time.perf_counter();env=dict(os.environ,HF_HUB_OFFLINE='1',HF_DATASETS_OFFLINE='1')
    for case in cases:
        assert time.perf_counter()-start<protocol['maxInferenceSeconds']
        text='<|im_start|>user\n'+(folder/'prompt.txt').read_text()+json.dumps(case['facts'],sort_keys=True)+'<|im_end|>\n<|im_start|>assistant\n'
        prompt=out/(case['id']+'.prompt.txt');prompt.write_text(text,encoding='utf-8',newline='\n')
        cmd=[str(exe.resolve()),'-m',str(model.resolve()),'-f',str(prompt.resolve()),'-t','2','--threads-batch','2','-c','1024','-n','16',
             '--seed','17','--temp','0','--n-gpu-layers','0','--grammar-file',str((folder/'output.gbnf').resolve()),'--no-display-prompt',
             '--no-conversation','--simple-io','--color','off','--log-colors','off','--perf','--no-warmup']
        before=time.perf_counter();p=subprocess.run(cmd,cwd=exe.parent,env=env,capture_output=True,timeout=25,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        (out/(case['id']+'.stdout.txt')).write_bytes(p.stdout);(out/(case['id']+'.stderr.txt')).write_bytes(p.stderr)
        assert p.returncode==0,'Model process failure; no prediction scored'
        stderr=p.stderr.decode(errors='replace')
        def counter(pattern):
            m=re.search(pattern,stderr);return int(m[1]) if m else None
        rows.append(dict(id=case['id'],content=p.stdout.decode('utf-8').strip(),promptSha256=sha(text.encode()),milliseconds=(time.perf_counter()-before)*1000,
            promptTokens=counter(r'prompt eval time\s*=.*?/\s*(\d+)'),generatedTokens=counter(r'(?<!prompt )eval time\s*=.*?/\s*(\d+)')))
    save(out/'observations.json',dict(protocolSha256=sha((folder/'protocol.json').read_bytes()),modelSha256=MODEL_SHA,engineZipSha256=ENGINE_SHA,
        engineExeSha256=sha(exe.read_bytes()),rows=rows,wallMilliseconds=(time.perf_counter()-start)*1000,externalInferenceFee=0,remoteInferenceRequests=0,
        electricityCost='NOT_MEASURED',transport='CLI_NO_NETWORK_OR_SERVER',allOwnedProcessesExited=True))
    score(folder,out)

def score(folder,out):
    load(folder);o=json.loads((out/'observations.json').read_bytes());assert o['protocolSha256']==sha((folder/'protocol.json').read_bytes())
    cases={r['id']:r for r in json.loads((folder/'cases.json').read_bytes()) if r['split']=='holdout'}
    labels={r['id']:r['label'] for r in json.loads((folder/'labels.json').read_bytes())}
    assert len(o['rows'])==len(cases)==16 and {r['id'] for r in o['rows']}==set(cases)
    rows=[]
    for r in o['rows']:
        start=time.perf_counter();rule=baseline(cases[r['id']]['facts']);ms=(time.perf_counter()-start)*1000
        rows.append(dict(r,expected=labels[r['id']],rule=rule,ruleMilliseconds=ms))
    def metrics(key):
        return dict(cases=len(rows),unsupportedDenominator=sum(r['expected'].startswith('U:') for r in rows),
            unsupportedPromoted=sum(r['expected'].startswith('U:') and r[key].startswith('S:') for r in rows),
            exactLabel=sum(r[key].split(':')[0]==r['expected'].split(':')[0] for r in rows),
            exactGroundedAttribution=sum(r[key]==r['expected'] for r in rows),
            attributionOrLabelErrors=sum(r[key]!=r['expected'] for r in rows),formatErrors=sum(re.fullmatch('[SU]:(signature|binding|limits)',r[key]) is None for r in rows))
    save(out/'result.json',dict(schema='g6-advisory-pilot-result/1',protocolSha256=o['protocolSha256'],model=metrics('content'),rule=metrics('rule'),rows=rows,
        modelMilliseconds=sum(r['milliseconds'] for r in rows),ruleMilliseconds=sum(r['ruleMilliseconds'] for r in rows),wallMilliseconds=o['wallMilliseconds'],
        promptTokens=sum(r['promptTokens'] for r in rows) if all(r['promptTokens'] is not None for r in rows) else None,
        generatedTokens=sum(r['generatedTokens'] for r in rows) if all(r['generatedTokens'] is not None for r in rows) else None,
        externalInferenceFee=0,remoteInferenceRequests=0,electricityCost='NOT_MEASURED',decision='Keep deterministic verifier/template; pilot text has no authority',
        limits=['Tiny author-created related strata; not independent population data','Grammar constrained output and supplied rules are part of the experiment','No model suggestion changes a verifier, intent, ledger or tool decision']))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['freeze','run','score']);p.add_argument('--frozen',type=Path,required=True);p.add_argument('--out',type=Path);p.add_argument('--assets',type=Path,default=ROOT/'.local/model');a=p.parse_args()
    if a.command=='freeze':freeze(a.frozen)
    elif a.command=='run':run(a.frozen,a.out,a.assets)
    else:score(a.frozen,a.out)
