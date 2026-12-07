import test from 'node:test';
import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { fileURLToPath } from 'node:url';
import { buildWitness, replayWitness, renderHtml, escapeHtml, summarize } from '../src/gallery.mjs';

test('README demo reports a valid signature but rejects the wrong request', async () => {
  const { stdout, stderr } = await promisify(execFile)(process.execPath, ['src/cli.mjs'], {
    cwd: fileURLToPath(new URL('..', import.meta.url)), timeout: 10000,
  });
  assert.equal(stderr, '');
  const rows = stdout.split(/\r?\n/).filter(line => line.startsWith('{')).map(line => JSON.parse(line));
  assert.equal(rows.length, 8);
  assert.deepEqual(rows.find(row => row.id === 'wrong-request'), {
    id: 'wrong-request', signature: 'PASS', credential: 'PASS', binding: 'FAIL',
    scope: 'SUPPORTED', accepted: false, matchesExpected: true,
  });
  assert.match(stdout, /8\/8 expected outcomes matched/);
});

test('all gallery cases agree with fixed expected outcomes after public-only replay', async () => {
  const witness = await buildWitness();
  assert.equal(Object.hasOwn(witness.publicKeyJwk, 'd'), false);
  const first = await replayWitness(witness);
  const second = await replayWitness(JSON.parse(JSON.stringify(witness)));
  assert.equal(first.total, 8);
  assert.equal(first.passed, 8);
  assert.deepEqual(first.results.map(r => summarize(r.result)), second.results.map(r => summarize(r.result)));
  const html = renderHtml(first);
  assert.match(html, /wrong-request/);
  assert.match(html, /No computation proof/);
  assert.match(html, /Inspect public witness/);
});

test('witness text is escaped in offline HTML', async () => {
  assert.equal(escapeHtml('<script>"&\''), '&lt;script&gt;&quot;&amp;&#39;');
  const report = await replayWitness(await buildWitness());
  report.provenance = '<script>alert(1)</script>';
  const html = renderHtml(report);
  assert.equal(html.includes('<script>'), false);
  assert.match(html, /&lt;script&gt;/);
});
