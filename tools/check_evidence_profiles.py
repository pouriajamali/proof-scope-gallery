# Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
"""G6-owned actual producer acceptance; invoke under tools/run_bounded.py."""
import base64, copy, gc, hashlib, json, os, sqlite3, subprocess, sys, time, unittest, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from consumer.integrated import ReceiptConsumer, backend, bridge, check_pins, conformance, fixture, sha
from vendor.g2.adapters.lab_budget import Budget, BudgetError, NativeLab, canonical

OUT=Path(os.environ.get('G2_TEST_OUTPUT',ROOT/'artifacts/local-consumer'))
OUT.mkdir(parents=True,exist_ok=True)
EVIDENCE={}
def fresh(label):return OUT/(label+'-'+uuid.uuid4().hex[:8])
def native_rows(book):
    with sqlite3.connect(book/'journal/book.sqlite') as c:return c.execute('SELECT request_id,receipt,receipt_hash FROM journal ORDER BY seq').fetchall()

class Tests(unittest.TestCase):
    def test_pins_and_preserved_verifier(self):
        self.assertEqual(check_pins(),339)
        self.assertEqual(sha((ROOT/'src/profile.mjs').read_bytes()),'7bebe2c8c59edae4dec47c4d83010830b95c639abbd9370aaed3ef1182b62a63')

    def test_real_cmp02_commit_refund_exact_receipt(self):
        c=ReceiptConsumer.create(fresh('budget'));p=fixture('refund');bind=c.intent(p,'reserve',125)
        reserved=c.apply_checked(bind);committed=c.apply_checked(c.intent(p,'commit'))
        self.assertEqual(reserved['status'],'RESERVED');self.assertEqual(committed['status'],'COMMITTED')
        self.assertEqual(c.apply_checked(c.intent(p,'commit')),committed)
        excessive=c.apply_checked(c.intent(p,'refund',126,'refund-too-large'))
        self.assertEqual(excessive['status'],'REJECTED')
        refunded=c.apply_checked(c.intent(p,'refund',125,'refund-exact'))
        self.assertEqual(refunded['status'],'REFUNDED');self.assertEqual(c.budget.status()['quota']['usedMinor'],0)
        self.assertEqual(len(native_rows(c.root)),2)
        EVIDENCE['cmp02Positive']=dict(reserve=reserved,commit=committed,excessive=excessive,refund=refunded,status=c.budget.status(),nativeRows=native_rows(c.root))

    def test_actual_consumer_nonce_and_charge_identity_across_restart(self):
        c=ReceiptConsumer.create(fresh('consumer'));p=fixture('consume');r=c.consume([p,p]);a,b=r['results']
        self.assertEqual(a['budget'],'COMMITTED');self.assertEqual(a['service'],'signed-output-bound')
        self.assertEqual(b['budget'],'NOT_DISPATCHED');self.assertEqual(b['signature']['signature']['status'],'PASS')
        self.assertEqual(b['signature']['replay']['status'],'FAIL');self.assertEqual(len(native_rows(c.root)),1)
        again=ReceiptConsumer(c.root).consume([p])['results'][0]
        self.assertEqual(again['budget'],'COMMITTED');self.assertEqual(again['receipts'],a['receipts'])
        self.assertEqual(len(native_rows(c.root)),1)
        EVIDENCE['consumerAcceptance']=dict(session=r,reopened=again,nativeEffectCount=1,replayLimit='No cross-process signature nonce guarantee; CMP02 charge is idempotent')

    def test_consumer_crypto_binding_time_revocation_negatives(self):
        c=ReceiptConsumer.create(fresh('negative'));p=fixture('negative');proofs=[]
        x=copy.deepcopy(p);x['expected']['requestId']='other';proofs.append(x)
        x=copy.deepcopy(p);x['expected']['domain']='wrong';proofs.append(x)
        x=copy.deepcopy(p);x['expected']['model']['version']='wrong';proofs.append(x)
        x=copy.deepcopy(p);x['outputBase64']=base64.b64encode(b'WRONG').decode();proofs.append(x)
        x=copy.deepcopy(p);x['now']='2026-01-03T00:00:00.000Z';proofs.append(x)
        x=copy.deepcopy(p);x['trustedKeys'][0]['revoked']=True;proofs.append(x)
        x=copy.deepcopy(p);x['claim']='quality';proofs.append(x)
        x=copy.deepcopy(p);parts=x['token'].split('.');parts[2]=('A' if parts[2][0]!='A' else 'B')+parts[2][1:];x['token']='.'.join(parts);proofs.append(x)
        rows=c.consume(proofs)['results']
        self.assertTrue(all(r['budget']=='NOT_DISPATCHED' for r in rows));self.assertEqual(len(native_rows(c.root)),0)
        self.assertEqual(rows[0]['signature']['signature']['status'],'PASS');self.assertEqual(rows[0]['signature']['binding']['status'],'FAIL')
        self.assertEqual(rows[-1]['signature']['signature']['status'],'FAIL')
        EVIDENCE['consumerNegatives']=rows

    def test_actual_consumer_key_rotation_and_revocation(self):
        c=ReceiptConsumer.create(fresh('rotated-consumer'))
        old=fixture('rotate')
        new=bridge(dict(mode='fixture',requestId='rotate',amount='125',kid='https://issuer.example.test/keys/rotated'))
        keys=[dict(old['trustedKeys'][0],revoked=True),new['trustedKeys'][0]]
        old['trustedKeys']=copy.deepcopy(keys);new['trustedKeys']=copy.deepcopy(keys)
        r=c.consume([old,new,new])['results']
        self.assertEqual([x['budget'] for x in r],['NOT_DISPATCHED','COMMITTED','NOT_DISPATCHED'])
        self.assertEqual(r[0]['signature']['signature']['status'],'PASS')
        self.assertEqual(r[0]['signature']['credential']['status'],'FAIL')
        self.assertEqual(r[1]['signature']['credential']['status'],'PASS')
        self.assertEqual(r[2]['signature']['replay']['status'],'FAIL')
        self.assertEqual(len(native_rows(c.root)),1)
        EVIDENCE['consumerKeyRotation']=r

    def test_valid_signed_foreign_unit_never_rescaled(self):
        c=ReceiptConsumer.create(fresh('units'))
        p=bridge(dict(mode='fixture',requestId='foreign',amount='125',asset='USD',unit='microusd'))
        r=c.consume([p])['results'][0]
        self.assertTrue(r['signature']['accepted']);self.assertEqual(r['budget'],'INVALID_UNIT');self.assertEqual(len(native_rows(c.root)),0)

    def test_real_cmp02_unknown_response_loss_recovery_same_identity(self):
        root=fresh('lost-response');Budget.create(root,1000,backend())
        class LostOnce(NativeLab):
            def post(self,*args):
                super().post(*args)  # Real native effect committed, actual response deliberately lost.
                raise BudgetError('G6_INJECTED_RESPONSE_LOSS')
        c=ReceiptConsumer(root,native=LostOnce(backend().cli,backend().prepared),clock=lambda:1000)
        p=fixture('uncertain');v=bridge(p);first=c.charge(p,v)
        self.assertEqual(first['budget'],'UNKNOWN');self.assertEqual(len(native_rows(root)),1)
        commit_id=c.intent(p,'commit')['requestId'];pending=c.budget.inspect(commit_id)
        self.assertEqual(pending['status'],'UNKNOWN');self.assertEqual(c.budget.status()['quota']['heldMinor'],125)
        recovery=ReceiptConsumer(root,clock=lambda:62000);r=recovery.recover(commit_id)
        self.assertEqual(r['status'],'COMMITTED');self.assertEqual(len(native_rows(root)),1)
        self.assertEqual(recovery.recover(commit_id),r)
        EVIDENCE['actualResponseLoss']=dict(first=first,pending=pending,recovered=r,status=recovery.budget.status(),nativeRows=native_rows(root),expiryMethod='explicit logical clock 1000->62000ms with unchanged 60000ms producer lease; not wall-clock crash/power loss')

    def test_real_unplanned_native_effect_retains_hold(self):
        c=ReceiptConsumer.create(fresh('hold'))
        backend().post(c.root,c.budget.meta['book_id'],dict(native_id='f'*64,kind='commit',amount=1))
        p=fixture('hold');r=c.charge(p,bridge(p))
        self.assertEqual(r['budget'],'HOLD');self.assertEqual(len(native_rows(c.root)),1)
        self.assertEqual(r['producerCode'],'JOURNAL_UNPLANNED_OR_CONFLICTING')
        EVIDENCE['actualHold']=r

    def test_wire_identity_and_no_false_zero(self):
        c=ReceiptConsumer.create(fresh('wire'));p=fixture('wire');i=c.intent(p,'reserve',125)
        c.apply_checked(i);changed=dict(i,amountMinor=126)
        with self.assertRaises(BudgetError) as cm:c.apply_checked(changed)
        self.assertEqual(cm.exception.status,'CONFLICT')
        for delta in [dict(unit='USD'),dict(scale=2.0),dict(amountMinor=125.0),dict(bindingDigest='wrong')]:
            with self.assertRaises(BudgetError) as cm:c.apply_checked(dict(i,**delta))
            self.assertEqual(cm.exception.status,'INVALID')
        self.assertEqual(c.budget.status()['quota']['heldMinor'],125);self.assertEqual(len(native_rows(c.root)),0)

    def test_actual_lifi_producer_frozen_positive_negative_cases(self):
        rows=[]
        for case in json.loads((ROOT/'vendor/g2/fixtures/cases.json').read_bytes())['cases']:
            r=conformance(dict(apiVersion='2.0',kind='legacy-lifi',trace=case['trace']))
            if 'error' in case['expected']:
                self.assertEqual(r['status'],'INVALID');self.assertEqual(r['code'],'LEGACY_'+case['expected']['error'])
            else:
                self.assertEqual(r['status'],'INTERPRETED')
                for k,v in case['expected'].items():self.assertEqual(r['producer']['result'][k],v,case['name']+' '+k)
                self.assertEqual(r['producer']['conformance']['verify'],'notPerformed')
                self.assertEqual(r['serviceExecution'],'not-proven')
            rows.append(dict(id=case['name'],actual=r,expected=case['expected']))
        self.assertEqual(len(rows),49);EVIDENCE['lifiActualProducer']=rows

    def test_actual_cctp_producer_positive_negative_cases(self):
        rows=[]
        for case in json.loads((ROOT/'vendor/g2/fixtures/evidence-v2/cases.json').read_bytes())['cases']:
            if not case['id'].startswith('cctp'):continue
            r=conformance(case['input']);self.assertEqual(r['status'],'INTERPRETED')
            p=r['producer'];last=p['observations'][-1]
            for k,v in case['expected'].items():
                self.assertEqual(p['duplicates'] if k=='duplicates' else last.get(k),v,case['id']+' '+k)
            self.assertEqual(p['original'],case['input'])
            self.assertEqual(last.get('verify'),'notPerformed')
            self.assertEqual(last.get('receive'),'unknown')
            self.assertEqual(r['cryptographicProof'],'not-performed-by-this-path')
            rows.append(dict(id=case['id'],actual=r,expected=case['expected']))
        self.assertEqual(len(rows),19);EVIDENCE['cctpActualProducer']=rows
        bad=json.loads((ROOT/'vendor/g2/fixtures/evidence-v2/cctp-demo.json').read_bytes());bad['apiVersion']='9'
        self.assertEqual(conformance(bad)['status'],'INVALID')

    def test_cli_security_and_operator_entrypoints(self):
        html=OUT/'security-gallery.html'
        p=subprocess.run(['node',str(ROOT/'src/cli.mjs'),'--security','--html',str(html)],cwd=ROOT,capture_output=True,timeout=30)
        self.assertEqual(p.returncode,0,p.stderr.decode());self.assertIn(b'11/11',p.stdout);self.assertIn('replay FAIL',html.read_text())
        EVIDENCE['securityCli']=p.stdout.decode()
        proof=fixture('cli');f=OUT/'operator-proof.json';f.write_text(json.dumps(proof))
        p=subprocess.run(['node',str(ROOT/'src/cli.mjs'),'--verify',str(f)],cwd=ROOT,capture_output=True,timeout=20)
        self.assertEqual(p.returncode,0);self.assertTrue(json.loads(p.stdout)['accepted'])
        f.write_text(json.dumps([proof,proof]));p=subprocess.run(['node',str(ROOT/'src/cli.mjs'),'--once-batch',str(f)],cwd=ROOT,capture_output=True,timeout=20)
        self.assertEqual([r['accepted'] for r in json.loads(p.stdout)['results']],[True,False])

if __name__=='__main__':
    started=time.perf_counter()
    with (OUT/'unittest.log').open('w',encoding='utf-8') as log:
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    gc.collect()
    (OUT/'acceptance.json').write_text(json.dumps(dict(schema='g6-actual-consumer-tests/1',tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),elapsedSeconds=time.perf_counter()-started,evidence=EVIDENCE,limits=['Synthetic LAB/scale2; two G2 stores, no global atomicity','One-process signature nonce protection; charge idempotence is separate','Response loss after actual native commit, not physical crash/power-loss','G2 native observations are not signature, execution, asset-receipt or settlement proofs']),indent=2)+'\n',encoding='utf-8')
    raise SystemExit(0 if result.wasSuccessful() else 1)
