// Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
import { readFile } from 'node:fs/promises';
import { verifyPublicProof } from '../src/consumer-proof.mjs';
const corpus = JSON.parse(await readFile(new URL('../contracts/cmp06/cases.json', import.meta.url), 'utf8'));
const rows = [];
for (const c of corpus.cases) {
  let result;
  try { result = await verifyPublicProof(c.proof); } catch (error) { result = { accepted: false, inputError: error.message }; }
  rows.push({ id: c.id, expected: c.expectedAccepted, actual: result.accepted, result });
}
console.log(JSON.stringify({ schema: 'g6-cmp06-conformance/1', passed: rows.filter(r => r.expected === r.actual).length, total: rows.length, rows }));
if (rows.some(r => r.expected !== r.actual)) process.exitCode = 1;
