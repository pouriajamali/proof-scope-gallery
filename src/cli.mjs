#!/usr/bin/env node
// Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname } from 'node:path';
import { buildWitness, replayWitness, renderHtml, summarize } from './gallery.mjs';
import { securityGallery } from './security-gallery.mjs';
import { verifyPublicProof, verifyBatch } from './consumer-proof.mjs';
import { SQLiteReplayStore } from './persistent-replay.mjs';

async function main() {
  const args = process.argv.slice(2);
  const options = {};
  for (let i = 0; i < args.length;) {
    if (args[i] === '--security') { options['--security'] = true; i++; continue; }
    if (!['--html', '--json', '--witness', '--replay', '--verify', '--once-batch', '--store'].includes(args[i]) || !args[i + 1]) throw new Error('Usage: node src/cli.mjs [--security] [--html file] [--json file] [--witness file] [--replay file] [--verify operator-proof.json [--store replay.sqlite] | --once-batch proofs.json]');
    options[args[i]] = args[i + 1]; i += 2;
  }
  if (options['--store'] && (!options['--verify'] || options['--once-batch'] || Object.keys(options).length !== 2)) throw new Error('--store requires only --verify and a persistent local database path');
  if (options['--verify'] || options['--once-batch']) {
    const raw = await readFile(options['--verify'] ?? options['--once-batch']);
    if (raw.length > 1048576) throw new Error('Input limit 1 MiB');
    const x = JSON.parse(raw.toString('utf8'));
    const result = options['--verify'] ? await verifyPublicProof(x, options['--store'] ? new SQLiteReplayStore(options['--store']) : undefined) : await verifyBatch(x);
    console.log(JSON.stringify(result));
    if (options['--verify'] && !result.accepted) process.exitCode = 1;
    return;
  }
  if (options['--security'] && (options['--witness'] || options['--replay'])) throw new Error('Security gallery uses fresh synthetic keys; use default gallery for exact public-witness export/replay');
  const witness = options['--security'] ? null : options['--replay'] ? JSON.parse(await readFile(options['--replay'], 'utf8')) : await buildWitness();
  const report = options['--security'] ? await securityGallery() : await replayWitness(witness);
  for (const row of report.results) console.log(JSON.stringify({ id: row.id, ...summarize(row.result), matchesExpected: row.matchesExpected }));
  console.log(`${report.passed}/${report.total} expected outcomes matched; verification ${report.elapsedMs.toFixed(2)} ms; fixed fixture time ${report.evaluationTime}`);
  for (const [flag, value] of [['--html', renderHtml(report)], ['--json', JSON.stringify(report, null, 2)], ['--witness', JSON.stringify(witness, null, 2)]]) {
    if (options[flag]) { await mkdir(dirname(options[flag]), { recursive: true }); await writeFile(options[flag], value); }
  }
  if (report.passed !== report.total) process.exitCode = 1;
}
main().catch(error => { console.error(error.message); process.exitCode = 1; });
