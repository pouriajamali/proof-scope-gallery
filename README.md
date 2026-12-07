# Proof Scope Gallery 1.0.0

**A valid signature can support the wrong request.** This offline gallery separates
real Ed25519 verification, request/model/input/output binding, issuer assertions,
quality, data rights, authority and settlement.

Author / Maintainer: **[Pouria Jamali](https://github.com/pouriajamali)**.
Copyright (c) 2026 Pouria Jamali. MIT; original dependency notices are retained.

**[Download the published 1.0.0 packages and SHA-256 checksums](https://github.com/pouriajamali/proof-scope-gallery/tree/940b8cd636def3bf93aa12375dfdacf469ef76df/releases/1.0.0)**
(source, npm archive, CMP-06 contract and Windows runtime overlay).

## Try it: signature PASS, request binding FAIL

The existing synthetic `wrong-request` case signs a receipt for `urn:task:B`
but asks the verifier to check it against the expected request `urn:task:A`.
From the repository root, with Node.js 22.14+ and npm:

```sh
npm ci --ignore-scripts
npm run demo
```

Expected output includes this line among the eight gallery cases:

```json
{"id":"wrong-request","signature":"PASS","credential":"PASS","binding":"FAIL","scope":"SUPPORTED","accepted":false,"matchesExpected":true}
```

The Ed25519 signature verifies with the ephemeral demo issuer's public key, and
the credential passes the fixture's trust/time checks. Request binding fails,
so the receipt is rejected for request A. `SUPPORTED` means the requested binding
claim is in scope; it does not mean the binding passed. The run ends with
`8/8 expected outcomes matched` and exits successfully because rejection is the
expected outcome. Keys and inputs are synthetic; the fixed fixture clock and
demo trust key establish no real identity, execution, quality, rights or settlement.

## Core: Node.js only

Requires Node.js 22.14+ and npm. Install the pinned `jose` 6.2.18 once (registry
access), or use the hash-checked local runtime overlay. All execution below is
offline. No accounts, real funds, real private keys, model or GPU are required.

```sh
npm ci --ignore-scripts
npm test
npm run demo
node src/cli.mjs --security --html artifacts/security.html
node src/cli.mjs --witness artifacts/public-witness.json
node src/cli.mjs --replay artifacts/public-witness.json
node tools/check_contract.mjs
```

The default gallery has 8 fixed expected outcomes. The security gallery exercises
11 cases using the same actual verifier: signature tamper, wrong request/domain,
expiry, future observation, revocation, rotation, unsupported quality and replay.
Open the generated standalone HTML; no server or external scripts are needed.
No visual-rendering certification is claimed; content and escaping are tested.

The receipt/profile remain 0.1.0, compatible with accepted G6 commit
`36f2cb3cb08e5a594cc0b34e7568f60d5cebdaa8`; the library distribution is 1.0.0.
This is a constrained VC profile, not a general VC validator or security audit.
Read the [claim matrix](docs/profile.md) and [CMP-06 contract](contracts/cmp06/README.md).

## Actual CMP-02 / CMP-03 consumer: separate prerequisites

The full Python consumer additionally needs **Python 3.13 / SQLite >=3.37,
Windows x64, installed .NET 10 runtime, and the exact pinned native runtime files**.
The Node core/npm package alone does not contain native G2 integration.
Use the source archive and separately supplied runtime overlay:

```sh
python -B tools/install_runtime.py PATH_TO_RUNTIME_OVERLAY.zip
python -B tools/check_runtime.py
python -B tools/run_bounded.py check_evidence_profiles.py fresh-local-suite
python -B tools/demo_consumer.py --out artifacts/fresh-consumer-demo
```

The suite invokes real G2 Budget/NativeLab and LI.FI/CCTP producer code, not only
expected fixtures. Positive/negative cases preserve receipt bytes, integer units,
UNKNOWN/HOLD and native observations. There is **no conversion** from USD/token
amounts into LAB/scale2. Actual response loss after a native commit is recovered
with the same saved identity. Two stores do not form a global transaction.
See [integration and acquisition](docs/integration.md) and [all prerequisites](docs/prerequisites.md).

For a trusted local operator, `--verify proof.json` verifies one public envelope;
`--once-batch proofs.json` uses one memory nonce store for an ordered batch.
The Python `consumer` CLI exposes fixture/create/consume/recover/conformance/check.
Trust keys, expected context, clock and intent are operator inputs, not agent
choices. The consumer is not an authenticated public service or authority engine.

## Evidence and limits

Original 1.0.0 delivery validation: 52 Node tests; 12 integration tests, including 49 actual LI.FI
and 19 actual CCTP cases; CMP-06 frozen positive/negative contract corpus. Exact
source/archive hashes and clean-directory reproduction are recorded with delivery.
CI is prohibited. Earlier linked CI runs are historical, never current evidence.

The [bounded local model pilot](docs/ai-evaluation.md) was negative: fixed rule
16/16 exact, model 0/16 strict exact attribution, 16/16 raw-format errors, and
12/12 unsupported cases received a support-label attempt. Raw engine output
includes an end-of-text marker; the strict raw and separate sensitivity results
are retained. This tiny related synthetic corpus is not a general AI benchmark.
The model cannot change verifier, permission, budget or tool decisions.

Signature nonce replay protection is **one-process memory only**. Restart and
multiple processes need a separate suitable store. G2's persisted charge
idempotence is a different property, not persistent signature replay protection.
No ZK/TEE/prover, real settlement, model execution, quality or rights are proved.

G3 has a documented same-owner consumption of CMP-06; G6 now consumes the pinned
CMP-02/03 producers itself. This is not outside adoption or market demand. G2's
acceptance of CMP-06 remains independently unverified. No second VC/TEE/ZK profile
was needed or started. See [phase closure](docs/phases.md), [contribution guide](CONTRIBUTING.md),
[notices](NOTICE.md) and [CI policy](docs/ci-policy.md).
