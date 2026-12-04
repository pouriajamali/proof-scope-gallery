// Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
import { exportJWK, importJWK } from 'jose';
import { verifyReceipt } from './profile.mjs';
import { verifyOnce, MemoryReplayStore } from './replay.mjs';
import { credentialFixture, expectedFixture, fixtureSigner, NOW, KID } from './fixtures.mjs';

export async function makeLabProof({ requestId = 'task-A', amount = '125', nonce = requestId, asset = 'LAB', unit = 'minor-scale2', kid = KID } = {}) {
  if (typeof requestId !== 'string' || !/^[A-Za-z0-9_-]{1,64}$/.test(requestId)
    || typeof amount !== 'string' || !/^[1-9][0-9]{0,12}$/.test(amount) || BigInt(amount) > 1000000000000n) throw new Error('Invalid synthetic LAB fixture parameters');
  const signer = await fixtureSigner();
  const c = credentialFixture(); const receipt = c.credentialSubject.serviceReceipt;
  c.credentialSubject.id = receipt.requestId = requestId;
  receipt.nonce = nonce;
  receipt.charge = { asset, unit, amount };
  receipt.quote = { id: 'quote-A', ...receipt.charge };
  return { token: await signer.sign(c, { kid }), expected: expectedFixture(c), now: NOW,
    claim: 'output-binding', outputBase64: Buffer.from('HELLO').toString('base64'),
    trustedKeys: [{ kid, issuer: signer.trustedKeys[0].issuer,
      publicKey: await exportJWK(signer.publicKey) }] };
}

export async function verifyPublicProof(proof, store) {
  if (!proof || !Array.isArray(proof.trustedKeys) || proof.trustedKeys.length > 16) throw new Error('Explicit pinned public trust configuration required');
  if (proof.claim !== 'output-binding') throw new Error('Consumer requires output-binding claim');
  const trustedKeys = await Promise.all(proof.trustedKeys.map(async k => {
    if (k?.publicKey?.d !== undefined || k?.publicKey?.kty !== 'OKP' || k?.publicKey?.crv !== 'Ed25519') throw new Error('Only public Ed25519 JWKs are accepted');
    return { ...k, publicKey: await importJWK(k.publicKey, 'EdDSA') };
  }));
  if (typeof proof.outputBase64 !== 'string' || proof.outputBase64.length > 131072
    || Buffer.from(proof.outputBase64, 'base64').toString('base64') !== proof.outputBase64) throw new Error('Canonical bounded output base64 required');
  const input = { token: proof.token, expected: proof.expected, now: proof.now, claim: proof.claim,
    trustedKeys, outputBytes: Buffer.from(proof.outputBase64, 'base64') };
  return store ? verifyOnce(input, store) : verifyReceipt(input);
}

export async function verifyBatch(proofs) {
  if (!Array.isArray(proofs) || proofs.length > 32) throw new Error('At most 32 proofs per process-local session');
  const store = new MemoryReplayStore(); const results = [];
  // Ordered; earlier nonce acceptance is retained for the entire batch.
  for (const proof of proofs) {
    try { results.push(await verifyPublicProof(proof, store)); }
    catch (error) { results.push({ accepted: false, inputError: error.message, replay: { status: 'NOT_RUN' } }); }
  }
  return { schema: 'g6-proof-session/1.0', replayScope: 'ONE_PROCESS_MEMORY_ONLY', results };
}
