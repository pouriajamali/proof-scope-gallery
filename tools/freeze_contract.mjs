// Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
import { mkdir, writeFile } from 'node:fs/promises';
import { makeLabProof } from '../src/consumer-proof.mjs';
import { tamperPayload } from '../src/fixtures.mjs';
const base = await makeLabProof({ requestId: 'cmp06-consumer', amount: '125' });
const wrong = structuredClone(base); wrong.expected.requestId = 'other-request';
const tampered = structuredClone(base); tampered.token = tamperPayload(tampered.token);
const expired = structuredClone(base); expired.now = '2026-01-03T00:00:00.000Z';
const revoked = structuredClone(base); revoked.trustedKeys[0].revoked = true;
const quality = structuredClone(base); quality.claim = 'quality';
const data = { schema: 'g6-cmp06-corpus/1', profile: 'vc-jws-eddsa-receipt/0.1.0', receipt: 'service-receipt/0.1.0',
  origin: 'New frozen synthetic signed credentials; public keys only; fixed historical evaluation clock',
  cases: [
    { id: 'valid', proof: base, expectedAccepted: true }, { id: 'wrong-request', proof: wrong, expectedAccepted: false },
    { id: 'tampered', proof: tampered, expectedAccepted: false }, { id: 'expired', proof: expired, expectedAccepted: false },
    { id: 'revoked', proof: revoked, expectedAccepted: false }, { id: 'unsupported-quality', proof: quality, expectedAccepted: false },
  ] };
await mkdir(new URL('../contracts/cmp06/', import.meta.url), { recursive: true });
await writeFile(new URL('../contracts/cmp06/cases.json', import.meta.url), JSON.stringify(data, null, 2)+'\n', { flag: 'wx' });
