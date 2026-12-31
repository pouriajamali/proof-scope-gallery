// Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, writeFile, rm, readFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { SQLiteReplayStore } from '../src/persistent-replay.mjs';
import { makeLabProof, verifyPublicProof } from '../src/consumer-proof.mjs';
import { tamperPayload, credentialFixture, expectedFixture, fixtureSigner, NOW, KID } from '../src/fixtures.mjs';
import { exportJWK } from 'jose';
const run = promisify(execFile);
const root = fileURLToPath(new URL('..', import.meta.url));
async function setup(t) {
  const dir = await mkdtemp(join(tmpdir(), 'g6-durable-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  return { dir, db: join(dir, 'replay.sqlite') };
}
async function cli(proof, db) {
  try { return { exit: 0, ...await run(process.execPath, ['src/cli.mjs', '--verify', proof, '--store', db], { cwd: root }) }; }
  catch (e) { return { exit: e.code, stdout: e.stdout, stderr: e.stderr }; }
}
test('a separate process reopening the same file rejects the second valid receipt', async t => {
  const { dir, db } = await setup(t);
  const path = join(dir, 'proof.json');
  await writeFile(path, JSON.stringify(await makeLabProof()));
  const first = await cli(path, db), second = await cli(path, db);
  assert.equal(first.exit, 0);
  assert.equal(JSON.parse(first.stdout).replay.code, 'CONSUMED');
  assert.equal(second.exit, 1);
  const result = JSON.parse(second.stdout);
  assert.equal(result.signature.status, 'PASS');
  assert.equal(result.binding.status, 'PASS');
  assert.equal(result.accepted, false);
  assert.equal(result.replay.code, 'ALREADY_CONSUMED');
});
test('eight independent processes racing the same new database admit exactly one', async t => {
  const { dir, db } = await setup(t);
  const path = join(dir, 'proof.json');
  await writeFile(path, JSON.stringify(await makeLabProof()));
  const results = (await Promise.all(Array.from({ length: 8 }, () => cli(path, db)))).map(x => JSON.parse(x.stdout));
  assert.equal(results.filter(r => r.accepted).length, 1);
  assert.equal(results.filter(r => r.replay.code === 'ALREADY_CONSUMED').length, 7);
  assert.ok(results.every(r => r.signature.status === 'PASS'));
});
test('rejected signature, binding, expiry and unsupported claim do not consume', async t => {
  const { db } = await setup(t);
  const proof = await makeLabProof();
  const store = new SQLiteReplayStore(db);
  for (const bad of [
    { ...proof, token: tamperPayload(proof.token) },
    { ...proof, expected: { ...proof.expected, requestId: 'other' } },
    { ...proof, now: '2027-01-01T00:00:00.000Z' },
  ]) {
    const r = await verifyPublicProof(bad, store);
    assert.equal(r.accepted, false);
    assert.equal(r.replay.status, 'NOT_RUN');
  }
  await assert.rejects(() => verifyPublicProof({ ...proof, claim: 'quality' }, store));
  await assert.rejects(() => readFile(db), { code: 'ENOENT' });
  assert.equal((await verifyPublicProof(proof, store)).accepted, true);
});
test('unavailable directory, corrupt database and incompatible database fail closed', async t => {
  const { dir } = await setup(t);
  const proof = await makeLabProof();
  const corrupt = join(dir, 'corrupt.sqlite');
  await writeFile(corrupt, 'not a database');
  const incompatible = join(dir, 'foreign.sqlite');
  await run('python', ['-c', 'import sqlite3,sys; c=sqlite3.connect(sys.argv[1]); c.execute("create table foreign_data(x)"); c.commit()', incompatible]);
  for (const db of [join(dir, 'missing', 'replay.sqlite'), corrupt, incompatible]) {
    const result = await verifyPublicProof(proof, new SQLiteReplayStore(db));
    assert.equal(result.signature.status, 'PASS');
    assert.equal(result.replay.code, 'STORAGE_ERROR');
    assert.equal(result.accepted, false);
  }
  assert.equal((await readFile(corrupt, 'utf8')), 'not a database');
});
test('exclusive storage lock times out closed and a later retry can consume', async t => {
  const { db, dir } = await setup(t);
  const ready = join(dir, 'ready');
  const locker = execFile('python', ['-c',
    'import sqlite3,sys,time,pathlib; c=sqlite3.connect(sys.argv[1]); c.execute("BEGIN EXCLUSIVE"); pathlib.Path(sys.argv[2]).touch(); time.sleep(30)', db, ready]);
  t.after(() => locker.kill());
  for (let i=0;i<100;i++) { try { await readFile(ready); break; } catch { await new Promise(r=>setTimeout(r,20)); } }
  await readFile(ready);
  const proof = await makeLabProof();
  const result = await verifyPublicProof(proof, new SQLiteReplayStore(db));
  assert.equal(result.replay.code, 'STORAGE_ERROR');
  locker.kill();
  await new Promise(resolve => locker.once('close', resolve));
  assert.equal((await verifyPublicProof(proof, new SQLiteReplayStore(db))).accepted, true);
});
test('capacity and backwards clock persist without evicting live entries', async t => {
  const { db } = await setup(t);
  const store = new SQLiteReplayStore(db, { maxEntries: 1 });
  const now = Date.parse(NOW);
  assert.equal(store.consume('sha256:'+'a'.repeat(64), now+1000, now).code, 'CONSUMED');
  assert.equal(new SQLiteReplayStore(db).consume('sha256:'+'b'.repeat(64), now+1000, now-1).code, 'CLOCK_ROLLBACK');
  assert.equal(store.consume('sha256:'+'b'.repeat(64), now+1000, now).code, 'CAPACITY');
  assert.equal(new SQLiteReplayStore(db).consume('sha256:'+'a'.repeat(64), now+1000, now).code, 'ALREADY_CONSUMED');
});
test('the same nonce in distinct signed domains has independent persistent scope', async t => {
  const { db } = await setup(t);
  const signer = await fixtureSigner();
  const store = new SQLiteReplayStore(db);
  for (const domain of ['https://a.example.test', 'https://b.example.test']) {
    const c = credentialFixture(); c.credentialSubject.serviceReceipt.domain = domain;
    const proof = { token: await signer.sign(c), expected: expectedFixture(c), now: NOW, claim:'output-binding',
      outputBase64: Buffer.from('HELLO').toString('base64'),
      trustedKeys:[{kid:KID, issuer:c.issuer, publicKey:await exportJWK(signer.publicKey)}] };
    assert.equal((await verifyPublicProof(proof, store)).accepted, true);
    assert.equal((await verifyPublicProof(proof, store)).replay.code, 'ALREADY_CONSUMED');
  }
});
