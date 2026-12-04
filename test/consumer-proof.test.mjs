// Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
import test from 'node:test';
import assert from 'node:assert/strict';
import { makeLabProof, verifyBatch, verifyPublicProof } from '../src/consumer-proof.mjs';
import { securityGallery } from '../src/security-gallery.mjs';

test('G3-compatible public proof envelope still verifies with unchanged receipt profile', async () => {
  const proof = await makeLabProof();
  assert.equal(Object.hasOwn(proof.trustedKeys[0].publicKey, 'd'), false);
  const r = await verifyPublicProof(JSON.parse(JSON.stringify(proof)));
  assert.equal(r.accepted, true);
  assert.equal(r.profile, 'vc-jws-eddsa-receipt/0.1.0');
  assert.deepEqual(proof.expected.charge, { asset: 'LAB', unit: 'minor-scale2', amount: '125' });
});

test('ordered consumer session consumes once and preserves signature vs replay result', async () => {
  const p = await makeLabProof(); const r = await verifyBatch([p, p]);
  assert.deepEqual(r.results.map(x => x.accepted), [true, false]);
  assert.equal(r.results[1].signature.status, 'PASS');
  assert.equal(r.results[1].replay.status, 'FAIL');
});

test('public input rejects private keys, noncanonical output and unsupported claim', async () => {
  const p = await makeLabProof();
  for (const modify of [x => { x.trustedKeys[0].publicKey.d = 'not-a-real-key'; }, x => { x.outputBase64 += '!'; }, x => { x.claim = 'quality'; }]) {
    const x = structuredClone(p); modify(x); await assert.rejects(verifyPublicProof(x));
  }
  await assert.rejects(verifyBatch(Array(33).fill(p)));
});

test('input rejection does not consume a subsequent valid proof nonce', async () => {
  const p = await makeLabProof(); const bad = structuredClone(p); bad.expected.domain = 'wrong';
  const r = await verifyBatch([bad, p]);
  assert.deepEqual(r.results.map(x => x.accepted), [false, true]);
  assert.equal(r.results[0].replay.status, 'NOT_RUN');
});

test('security gallery exercises real crypto, trust, expiry, rotation and replay independently', async () => {
  const r = await securityGallery(); assert.equal(r.passed, 11); assert.equal(r.total, 11);
  assert.equal(r.results.find(c => c.id === 'revoked').result.signature.status, 'PASS');
  assert.equal(r.results.find(c => c.id === 'expired').result.credential.status, 'FAIL');
  assert.equal(r.results.find(c => c.id === 'rotated-key').result.accepted, true);
});
