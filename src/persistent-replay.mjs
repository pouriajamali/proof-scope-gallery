// Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';

/** Synchronous SQLite adapter for cooperating local processes on one host. */
export class SQLiteReplayStore {
  constructor(path, { python = 'python', maxEntries = 100000 } = {}) {
    if (typeof path !== 'string' || !path || path === ':memory:') throw new Error('A persistent file path is required');
    if (!Number.isSafeInteger(maxEntries) || maxEntries < 1) throw new Error('Invalid replay capacity');
    this.path = resolve(path);
    this.python = python;
    this.maxEntries = maxEntries;
  }
  consume(key, expiresAt, now) {
    try {
      return JSON.parse(execFileSync(this.python, ['-B', fileURLToPath(new URL('./sqlite-replay.py', import.meta.url)), this.path], {
        input: JSON.stringify({ key, expiresAt, now, maxEntries: this.maxEntries }),
        encoding: 'utf8', timeout: 15000, maxBuffer: 4096, windowsHide: true,
      }));
    } catch {
      return { accepted: false, code: 'STORAGE_ERROR', reason: 'Persistent replay storage unavailable; fail closed' };
    }
  }
}
