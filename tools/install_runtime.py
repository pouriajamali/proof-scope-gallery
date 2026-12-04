# Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
"""Install a supplied local overlay only after all frozen member hashes match."""
import argparse,hashlib,json,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);a=p.parse_args()
    expected=[]
    for n in ['runtime-lock.json','jose-lock.json']:expected+=json.loads((ROOT/'vendor'/n).read_bytes())['files']
    with zipfile.ZipFile(a.archive) as z:
        # Inspect everything before writing; no native code is run by installation.
        required={r['path'] for r in expected}
        if not required.issubset(z.namelist()):raise ValueError('Incomplete runtime overlay')
        for r in expected:
            target=(ROOT/r['path']).resolve()
            if not target.is_relative_to(ROOT):raise ValueError('Unsafe runtime path')
            raw=z.read(r['path'])
            if hashlib.sha256(raw).hexdigest()!=r['sha256']:raise ValueError('Runtime hash mismatch: '+r['path'])
            if target.exists() and target.read_bytes()!=raw:raise ValueError('Refuse to replace different local runtime: '+r['path'])
        for r in expected:
            target=ROOT/r['path'];target.parent.mkdir(parents=True,exist_ok=True)
            if not target.exists():target.write_bytes(z.read(r['path']))
    print(json.dumps(dict(checked=len(expected),installed=True,codeExecuted=False)))
if __name__=='__main__':main()
