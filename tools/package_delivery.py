# Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
"""Deterministic public source/CMP06 archives and separately pinned runtime overlay."""
import argparse, hashlib, json, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
VERSION='1.0.0'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(x):return (json.dumps(x,indent=2,ensure_ascii=True)+'\n').encode()
def archive(target,members,metadata):
    members=dict(members)
    manifest=dict(schema='g6-delivery-manifest/1',version=VERSION,author='Pouria Jamali',authorUrl='https://github.com/pouriajamali',**metadata,
        files=[dict(path=n,bytes=len(b),sha256=sha(b)) for n,b in sorted(members.items())])
    members['DELIVERY-MANIFEST.json']=encoded(manifest)
    import io
    buffer=io.BytesIO()
    with zipfile.ZipFile(buffer,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(members.items()):
            info=zipfile.ZipInfo(n,(2026,12,4,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            info.create_system=3;info.external_attr=0o100644<<16;z.writestr(info,b)
    raw=buffer.getvalue()
    if target.exists() and target.read_bytes()!=raw:raise ValueError('Refuse overwrite of different package: '+str(target))
    target.write_bytes(raw)
    return dict(name=target.name,bytes=len(raw),sha256=sha(raw),manifestSha256=sha(members['DELIVERY-MANIFEST.json']))

def source_members():
    allowed={'src','test','fixtures','docs','consumer','vendor','tools','evaluation','contracts','.github','examples'}
    rootfiles={'AGENTS.md','README.md','LICENSE','NOTICE.md','CONTRIBUTING.md','package.json','package-lock.json','.gitignore','.gitattributes'}
    members={}
    for p in ROOT.rglob('*'):
        if not p.is_file():continue
        rel=p.relative_to(ROOT);parts=rel.parts
        if parts[0] not in allowed and rel.as_posix() not in rootfiles:continue
        if '__pycache__' in parts or p.suffix=='.pyc':continue
        if rel.as_posix().startswith('.github/workflows/'):raise ValueError('Runnable workflow forbidden')
        if p.suffix.lower() in ('.exe','.dll','.gguf','.sqlite','.db','.zip','.tgz'):raise ValueError('Unexpected binary/state in source package: '+str(rel))
        members[rel.as_posix()]=p.read_bytes()
    return members

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    members=source_members();rows=[]
    rows.append(archive(a.out/f'proof-scope-gallery-{VERSION}-source.zip',members,dict(kind='PUBLIC_SOURCE_NO_GIT_HISTORY',license='MIT; original third-party notices retained')))
    focused={n:b for n,b in members.items() if n.startswith(('src/','test/','fixtures/','docs/','contracts/cmp06/')) or n in ('package.json','package-lock.json','LICENSE','NOTICE.md') or n in ('tools/receipt-bridge.mjs','tools/check_contract.mjs')}
    focused['README.md']=members['contracts/cmp06/README.md']
    rows.append(archive(a.out/'proof-scope-gallery-cmp06-0.1.0.zip',focused,dict(kind='CMP06_NODE_CONTRACT_AND_EXAMPLES',profile='vc-jws-eddsa-receipt/0.1.0',receipt='service-receipt/0.1.0',jose='6.2.18',scope='Core JS verifier/contract only; native G2 consumer requires full source and runtime overlay')))
    runtime={}
    for lock in ('runtime-lock.json','jose-lock.json'):
        for r in json.loads((ROOT/'vendor'/lock).read_bytes())['files']:
            raw=(ROOT/r['path']).read_bytes()
            if sha(raw)!=r['sha256']:raise ValueError('Runtime mismatch: '+r['path'])
            runtime[r['path']]=raw
    runtime['README-RUNTIME.md']=b'G6 1.0.0 runtime overlay. Extract over matching source root using tools/install_runtime.py. Requires Windows x64, Python 3.13, Node.js 22.14+, and installed .NET 10 runtime. Contains accepted existing native files and pinned jose; no model weights, books, secrets or new binaries. Original notices retained. Author: Pouria Jamali https://github.com/pouriajamali\n'
    rows.append(archive(a.out/f'proof-scope-gallery-{VERSION}-windows-x64-runtime.zip',runtime,dict(kind='OPTIONAL_RUNTIME_OVERLAY',scope='Existing native Ledger and G2 wrapper; pinned jose; Windows x64 only; interpreters not bundled')))
    for tgz in sorted(a.out.glob('*.tgz')):rows.append(dict(name=tgz.name,bytes=tgz.stat().st_size,sha256=sha(tgz.read_bytes())))
    (a.out/'packages.json').write_bytes(encoded(dict(schema='g6-packages/1',version=VERSION,packages=rows)))
    (a.out/'SHA256SUMS.txt').write_text(''.join(r['sha256']+'  '+r['name']+'\n' for r in rows),encoding='utf-8',newline='\n')
    print(json.dumps(rows))
if __name__=='__main__':main()
