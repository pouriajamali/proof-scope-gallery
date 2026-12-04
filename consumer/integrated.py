# Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
"""Actual CMP02/03 producers; no replacement ledger, conversion or chain proof."""
import hashlib
import json
from pathlib import Path
import subprocess

from vendor.g2.adapters.lab_budget import Budget, NativeLab, BudgetError, canonical
from vendor.g2.adapters.runner import replay as producer_replay
from vendor.g2.adapters import evidence_profiles

ROOT = Path(__file__).resolve().parents[1]

def sha(raw): return hashlib.sha256(raw).hexdigest()

def check_pins(*, runtime=True):
    locks = [ROOT/'vendor/pins.json'] + ([ROOT/'vendor/runtime-lock.json',ROOT/'vendor/jose-lock.json'] if runtime else [])
    checked = 0
    for lock in locks:
        for row in json.loads(lock.read_bytes())['files']:
            p = (ROOT/row['path']).resolve()
            if not p.is_relative_to(ROOT) or sha(p.read_bytes()) != row['sha256']:
                raise ValueError('Pinned dependency missing/mismatched: '+row['path'])
            checked += 1
    return checked

def backend():
    return NativeLab(ROOT/'.local/g2/native-cli/TraceCli.dll', ROOT/'.local/g2/ledger-prepared')

def bridge(payload):
    raw = canonical(payload).encode()
    if len(raw) > 1048576: raise ValueError('Bridge limit 1 MiB')
    p = subprocess.run(['node', str(ROOT/'tools/receipt-bridge.mjs')], input=raw,
                       cwd=ROOT, capture_output=True, timeout=30)
    if p.returncode: raise ValueError('Verifier bridge rejected input: '+p.stderr.decode(errors='replace')[:500])
    return json.loads(p.stdout)

def fixture(request_id='task-A', amount='125'):
    return bridge(dict(mode='fixture', requestId=request_id, amount=amount))

class ReceiptConsumer:
    def __init__(self, root, *, native=None, clock=None):
        self.root = Path(root).resolve()
        self.native = native or backend()
        self.budget = Budget(self.root, self.native, _clock=clock)

    @classmethod
    def create(cls, root, cap=1000):
        check_pins()
        Budget.create(root, cap, backend())
        return cls(root)

    def intent(self, proof, operation, amount=0, request_id=None):
        identity = sha(proof['expected']['requestId'].encode())[:40]
        return dict(profile='lab-budget-recovery-v1', version='1.0',
            storeId=self.budget.meta['store_id'], unit='LAB', scale=2,
            requestId=request_id or operation+'_'+identity, operation=operation,
            reservationId='r_'+identity, amountMinor=amount,
            bindingDigest=sha(canonical(proof).encode()))

    def apply_checked(self, intent):
        result = self.budget.apply(canonical(intent).encode())
        if result.get('status') not in ('RESERVED','RELEASED','COMMITTED','REFUNDED','REJECTED'):
            return result  # UNKNOWN is never converted to rejection, zero or success.
        raw = result.get('receipt')
        if not isinstance(raw, str) or sha(raw.encode()) != result.get('receiptSha256'):
            raise ValueError('Producer exact receipt bytes/hash mismatch')
        body = json.loads(raw)
        for k in ('profile','version','storeId','unit','scale','requestId','operation','reservationId','bindingDigest'):
            if body.get(k) != intent[k]: raise ValueError('Producer receipt binding mismatch: '+k)
        if body.get('requestDigest') != sha(canonical(intent).encode()): raise ValueError('Request digest mismatch')
        return result

    def charge(self, proof, verification):
        result = dict(signature=verification, budget='NOT_DISPATCHED', service='rejected',
                      execution='issuer-asserted', quality='not-proven', dataRights='not-proven',
                      authorization='operator-supplied-context-only', settlement='not-proven',
                      replayScope='ONE_PROCESS_SIGNATURE_NONCE; CMP02_IDEMPOTENT_CHARGE_ACROSS_RESTART')
        if not verification.get('accepted'): return result
        charge = proof['expected']['charge']
        if charge.get('asset') != 'LAB' or charge.get('unit') != 'minor-scale2':
            result['budget']='INVALID_UNIT'; return result
        amount = charge.get('amount')
        if not isinstance(amount,str) or not amount.isascii() or not amount.isdigit() or str(int(amount))!=amount or not 1<=int(amount)<=10**12:
            result['budget']='INVALID_AMOUNT'; return result
        receipts=[]
        try:
            for operation, n, wanted in [('reserve',int(amount),'RESERVED'),('commit',0,'COMMITTED')]:
                r=self.apply_checked(self.intent(proof,operation,n));receipts.append(r)
                if r['status']!=wanted:
                    result.update(budget=r['status'],receipts=receipts);return result
            result.update(budget='COMMITTED',service='signed-output-bound',receipts=receipts)
        except BudgetError as ex:
            result.update(budget=ex.status,producerCode=ex.code,receipts=receipts)
        return result

    def consume(self, proofs):
        verified=bridge(dict(mode='batch',proofs=proofs))
        return dict(schema='g6-consumer-session/1.0',
            results=[self.charge(proof,v) for proof,v in zip(proofs,verified['results'])],
            scope=verified['replayScope'], globalAtomicity='not-claimed')

    def recover(self, request_id):
        try:return self.budget.recover(request_id)
        except BudgetError as ex:return dict(status=ex.status,code=ex.code)

def conformance(trace):
    """Invokes the producer for LI.FI or CCTP; original bytes/axes remain intact."""
    try:
        result=producer_replay(trace, ROOT/'.local/g2/native-cli/TraceCli.dll')
        return dict(schema='g6-conformance-acceptance/1.0',status='INTERPRETED',producer=result,
                    cryptographicProof='not-performed-by-this-path',
                    serviceExecution='not-proven',settlement='not-proven',quality='not-proven')
    except evidence_profiles.EvidenceError as ex:
        return dict(schema='g6-conformance-acceptance/1.0',status='INVALID',code=str(ex),
                    cryptographicProof='not-performed-by-this-path',serviceExecution='not-proven',settlement='not-proven',quality='not-proven')
