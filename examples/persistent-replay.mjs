// Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
// Writes only a synthetic public envelope; the ephemeral private signer is discarded.
import { mkdir, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { makeLabProof } from '../src/consumer-proof.mjs';
const directory = resolve(process.argv[2] ?? 'artifacts/persistent-demo');
await mkdir(directory, { recursive: true });
await writeFile(resolve(directory, 'proof.json'), JSON.stringify(await makeLabProof(), null, 2));
console.log(JSON.stringify({ schema: 'g6-persistent-demo/1', proof: resolve(directory, 'proof.json'), synthetic: true }));
