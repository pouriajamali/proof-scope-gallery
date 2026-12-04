# Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
import argparse, json
from pathlib import Path
from .integrated import ReceiptConsumer, check_pins, conformance, fixture

def main():
    p=argparse.ArgumentParser(description='G6 local synthetic CMP02/03 consumer; operator inputs only')
    p.add_argument('command', choices=['check','fixture','create','consume','recover','conformance'])
    p.add_argument('--root',type=Path);p.add_argument('--input',type=Path)
    p.add_argument('--request-id',default='task-A');p.add_argument('--amount',default='125')
    a=p.parse_args()
    if a.command=='check':result=dict(checked=check_pins(),mismatches=0)
    elif a.command=='fixture':result=fixture(a.request_id,a.amount)
    elif a.command=='create':
        if not a.root:p.error('--root required')
        obj=ReceiptConsumer.create(a.root);result=obj.budget.status()
    elif a.command=='recover':result=ReceiptConsumer(a.root).recover(a.request_id)
    else:
        if not a.input:p.error('--input required')
        raw=a.input.read_bytes()
        if len(raw)>1048576:raise ValueError('Input limit 1 MiB')
        from vendor.g2.adapters.evidence_profiles import loads
        x=loads(raw)
        check_pins()
        result=conformance(x) if a.command=='conformance' else ReceiptConsumer(a.root).consume(x)
    print(json.dumps(result,ensure_ascii=True))
    return 0

if __name__=='__main__':
    try:raise SystemExit(main())
    except (ValueError,OSError) as ex:print(json.dumps(dict(error=str(ex))));raise SystemExit(2)
