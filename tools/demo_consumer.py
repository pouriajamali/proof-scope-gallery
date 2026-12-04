# Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
"""Runnable local consumer gallery over the actual pinned G2 producers."""
import argparse, html, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from consumer.integrated import ReceiptConsumer, check_pins, fixture, conformance

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    out=a.out.resolve()
    if not out.is_relative_to(ROOT/'artifacts'):raise ValueError('Use a fresh directory under this project artifacts/')
    check_pins();out.mkdir(parents=True,exist_ok=False)
    c=ReceiptConsumer.create(out/'LAB-book');proof=fixture('demo-consumer')
    session=c.consume([proof,proof])
    lifi=json.loads((ROOT/'vendor/g2/fixtures/cases.json').read_bytes())['cases']
    cctp=json.loads((ROOT/'vendor/g2/fixtures/evidence-v2/cases.json').read_bytes())['cases']
    observations=[]
    for case in lifi:
        if case['name'] in ('complete-no-service','paid-service-failed','service-wrong-requestId'):
            observations.append(dict(id=case['name'],result=conformance(dict(apiVersion='2.0',kind='legacy-lifi',trace=case['trace']))))
    for case in cctp:
        if case['id'] in ('cctp-complete','cctp-pending','cctp-wrong-tx'):
            observations.append(dict(id=case['id'],result=conformance(case['input'])))
    result=dict(schema='g6-actual-consumer-gallery/1',author='Pouria Jamali',authorUrl='https://github.com/pouriajamali',
        producer='G2 5a37c19f0338190fedb4690d9bc90519b88e72cd',session=session,observations=observations,
        quota=c.budget.status(),limits=['Synthetic LAB/scale2 only','Signature nonce replay is process-local; charge idempotence is a separate G2 property',
            'Attestation availability and reported LI.FI delivery do not prove cryptographic verification, execution or settlement','Operator supplies trust/expected context; no general authorization service'])
    raw=json.dumps(result,indent=2,ensure_ascii=True)+'\n';(out/'consumer-result.json').write_text(raw,encoding='utf-8',newline='\n')
    rows=''.join('<tr><td>'+html.escape(str(r['signature'].get('signature',{}).get('status','NOT_RUN')))+'</td><td>'+html.escape(r['service'])+'</td><td>'+html.escape(r['budget'])+'</td><td>'+html.escape(r['signature'].get('replay',{}).get('status','NOT_RUN'))+'</td><td>'+html.escape(r['settlement'])+'</td></tr>' for r in session['results'])
    body='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>G6 actual producer gallery</title><style>body{font:16px/1.6 system-ui;max-width:1000px;margin:40px auto;padding:20px;background:#0b1723;color:#e6edf3}table{width:100%;border-collapse:collapse}td,th{padding:10px;border-bottom:1px solid #456}pre{overflow:auto;max-height:650px}a{color:#82d5ee}</style><h1>Signature, service and settlement are different claims</h1><p>Author / Maintainer: <a href="https://github.com/pouriajamali">Pouria Jamali</a>. Actual pinned G2 producer, local synthetic data.</p><table><tr><th>Signature</th><th>Service</th><th>LAB budget</th><th>Nonce</th><th>Settlement</th></tr>'+rows+'</table><p>A committed LAB charge is not real payment. A replay rejection can retain a valid signature. CCTP reported attestation is not signature verification or asset receipt.</p><details><summary>Inspect original observations and actual producer output</summary><pre>'+html.escape(raw)+'</pre></details></html>'
    (out/'consumer-gallery.html').write_text(body,encoding='utf-8',newline='\n')
    print(json.dumps(dict(out=str(out),budget=[r['budget'] for r in session['results']],observations=len(observations))))

if __name__=='__main__':main()
