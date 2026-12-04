# Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
"""Verify a deterministic delivery manifest before safe local extraction."""
import argparse,hashlib,json,zipfile
from pathlib import Path
def verify(archive,target=None):
    with zipfile.ZipFile(archive) as z:
        manifest=json.loads(z.read('DELIVERY-MANIFEST.json'))
        names=[r['path'] for r in manifest['files']]
        if len(names)!=len(set(names)) or set(z.namelist())!=set(names+['DELIVERY-MANIFEST.json']):raise ValueError('Archive member set mismatch')
        for r in manifest['files']:
            p=Path(r['path'])
            if p.is_absolute() or '..' in p.parts or '\\' in r['path'] or ':' in r['path']:raise ValueError('Unsafe archive path')
            raw=z.read(r['path'])
            if len(raw)!=r['bytes'] or hashlib.sha256(raw).hexdigest()!=r['sha256']:raise ValueError('Archive hash mismatch: '+r['path'])
        if target:
            target=Path(target).resolve();target.mkdir(parents=True,exist_ok=False)
            for n in z.namelist():
                dest=(target/n).resolve()
                if not dest.is_relative_to(target):raise ValueError('Unsafe extraction')
                dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(n))
        return dict(files=len(names),version=manifest['version'],manifestSha256=hashlib.sha256(z.read('DELIVERY-MANIFEST.json')).hexdigest(),verified=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--extract',type=Path);a=p.parse_args()
    print(json.dumps(verify(a.archive,a.extract)))
