// Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
import { readFileSync } from 'node:fs';
import { makeLabProof, verifyPublicProof, verifyBatch } from '../src/consumer-proof.mjs';
try {
  const raw = readFileSync(0);
  if (raw.length > 1048576) throw new Error('Bridge input exceeds 1 MiB');
  const x = JSON.parse(raw.toString('utf8'));
  const result = x.mode === 'fixture' ? await makeLabProof(x)
    : x.mode === 'batch' ? await verifyBatch(x.proofs) : await verifyPublicProof(x);
  console.log(JSON.stringify(result));
} catch (error) { console.error(JSON.stringify({ error: error.message })); process.exitCode = 2; }
