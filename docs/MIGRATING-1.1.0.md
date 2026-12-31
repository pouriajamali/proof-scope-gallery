# Upgrading to 1.1.0: one local replay history

Author / Maintainer: [Pouria Jamali](https://github.com/pouriajamali).
Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT.

The product version is 1.1.0. The pinned jose 6.2.18 verifier, receipt/profile
0.1.0, CMP-06 contract and frozen 1.0.0 archives remain unchanged. G2/G3 reference
consumers are not modified. This adapter is an independent, optional G6 consumer
facility. The 1.1.0 source release excludes old archives and binary runtimes.
Use the older runtime overlay only for its documented native integration paths;
the new persistent consumer needs Python and Node, not those native runtimes.

## Choose the path explicitly

Existing `--verify` without `--store` does not remember consumption. Existing
`--once-batch` retains its process-memory scope and output schema. For persistence:

```js
import { SQLiteReplayStore } from 'proof-scope-gallery/persistent-replay';
import { verifyPublicProof } from 'proof-scope-gallery/consumer';
const store = new SQLiteReplayStore('/operator-owned/local/replay.sqlite');
const result = await verifyPublicProof(operatorProof, store);
```

This is a local library example; the package is not published to a package registry.
In a source checkout import from `./src/persistent-replay.mjs` and
`./src/consumer-proof.mjs`. The optional constructor parameter `python` chooses
an installed interpreter; `maxEntries` defaults to 100000. All cooperating
processes must use a consistent operator-owned path and capacity.

Provide public trust configuration, expected context and evaluation time through
the trusted local operator. A fully accepted scoped receipt reaches the store
only after signature, trust/time, binding and scope checks. Key rotation does not
reset the key: consumption is keyed by issuer, domain, request and nonce, excluding
the signing key ID. Identical nonces in distinct domains remain independent.
The record contains a digest of that tuple, expiry and the store clock; no token,
signing key, raw input or receipt is written to the database.

## Atomicity and errors

Python 3.13+ / SQLite 3.37+ uses `BEGIN IMMEDIATE`, a unique primary key and
`synchronous=FULL`. A successful consumption is returned only after COMMIT.
Independent processes serialize through SQLite file locks. Lock acquisition has
a five-second timeout; the subprocess has a fifteen-second outer timeout.
The synchronous adapter blocks its caller while waiting and is intended for a
bounded local CLI, not a high-throughput service.

Output adds `replay.code` on this path: CONSUMED, ALREADY_CONSUMED, STORAGE_ERROR,
CLOCK_ROLLBACK, CAPACITY or INVALID_CLOCK. Signature PASS remains separate from
replay FAIL. Receipts rejected before storage report replay NOT_RUN and leave
the store untouched. Missing directories, corruption, incompatible schemas,
lock timeouts or an unavailable interpreter fail closed.

Database application ID and schema version 1 are checked; incompatible files are
not migrated. The persisted clock refuses a backwards time on a later consumption.
Rows are never pruned or evicted, including expired records; capacity exhaustion
fails closed. Plan capacity and state retention rather than deleting the file.
No migration of old in-memory history is possible: enable the store before
accepting receipts that need this guarantee.

## Boundaries and recovery

Use one local filesystem with working SQLite locking and durable storage.
Network filesystems, multiple hosts, database deletion/replacement, rollback of
backups, malicious writers and loss of storage are outside this guarantee.
A clock check inside the database cannot detect rollback of that database itself.
Do not copy a live database as an ad hoc backup. No power-loss fault injection or
hardware durability certification is claimed.

If the process dies after COMMIT but before delivering its result, a retry can
be rejected even if the application never performed its service. Consumption is
not atomic with service execution, payment or any external side effect. Treat
such outcomes as requiring operator reconciliation; do not reset the store.

The synthetic example uses a fixed fixture clock. Real operators must supply an
appropriate trusted clock and must not adopt the fixture's demo trust key.

## Local verification

```sh
node --test --test-concurrency=1 test/persistent-replay.test.mjs
node --test --test-concurrency=1
```

Tests exercise separate-process reopening, eight-process contention, distinct
domains, rejected receipts, corruption, incompatible files, a real exclusive
SQLite lock timeout, capacity and clock rollback. These are local tests, not
hosted CI or proof of distributed replay safety.
