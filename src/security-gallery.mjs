// Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
import { credentialFixture, expectedFixture, fixtureSigner, tamperPayload, NOW, ISSUER } from './fixtures.mjs';
import { verifyReceipt } from './profile.mjs';
import { verifyOnce, MemoryReplayStore } from './replay.mjs';
import { performance } from 'node:perf_hooks';

export async function securityGallery() {
  const signer = await fixtureSigner(); const base = credentialFixture(); const token = await signer.sign(base);
  const input = { token, expected: expectedFixture(base), now: NOW, trustedKeys: signer.trustedKeys };
  const rows = [];
  let elapsedMs = 0;
  async function add(id, changes, want, once, store) {
    const started = performance.now();
    const r = once ? await verifyOnce({ ...input, ...changes }, store) : await verifyReceipt({ ...input, ...changes });
    elapsedMs += performance.now() - started;
    const actual = [r.signature.status, r.credential.status, r.binding.status, r.replay?.status ?? 'NOT_USED', r.accepted];
    rows.push({ id, claim: changes.claim ?? 'request-binding', expectedOutcome: want, actual,
      result: r, matchesExpected: JSON.stringify(want) === JSON.stringify(actual) });
  }
  await add('valid', {}, ['PASS', 'PASS', 'PASS', 'NOT_USED', true]);
  await add('tampered', { token: tamperPayload(token) }, ['FAIL', 'NOT_RUN', 'NOT_RUN', 'NOT_USED', false]);
  await add('wrong-request', { expected: { ...input.expected, requestId: 'urn:task:B' } }, ['PASS', 'PASS', 'FAIL', 'NOT_USED', false]);
  await add('wrong-domain', { expected: { ...input.expected, domain: 'urn:other' } }, ['PASS', 'PASS', 'FAIL', 'NOT_USED', false]);
  await add('expired', { now: base.validUntil }, ['PASS', 'FAIL', 'NOT_RUN', 'NOT_USED', false]);
  await add('revoked', { trustedKeys: [{ ...signer.trustedKeys[0], revoked: true }] }, ['PASS', 'FAIL', 'NOT_RUN', 'NOT_USED', false]);
  const future = credentialFixture(); future.credentialSubject.serviceReceipt.observedAt = '2026-01-02T12:00:01.000Z';
  await add('future-observation', { token: await signer.sign(future) }, ['PASS', 'FAIL', 'NOT_RUN', 'NOT_USED', false]);
  const newSigner = await fixtureSigner(); const kid = `${ISSUER}/keys/rotated`;
  await add('rotated-key', { token: await newSigner.sign(base, { kid }), trustedKeys: [{ kid, issuer: ISSUER, publicKey: newSigner.publicKey }] }, ['PASS', 'PASS', 'PASS', 'NOT_USED', true]);
  await add('quality-unsupported', { claim: 'quality' }, ['PASS', 'PASS', 'PASS', 'NOT_USED', false]);
  const store = new MemoryReplayStore();
  await add('consume-first', {}, ['PASS', 'PASS', 'PASS', 'PASS', true], true, store);
  await add('consume-replayed', {}, ['PASS', 'PASS', 'PASS', 'FAIL', false], true, store);
  return { profile: 'vc-jws-eddsa-receipt/0.1.0', evaluationTime: NOW, provenance: 'Original synthetic security cases; real jose verifier; nonce store exists only for this process',
    elapsedMs, passed: rows.filter(r => r.matchesExpected).length, total: rows.length, results: rows };
}
