# Proof Scope Gallery 1.0.0

Author / Maintainer: [Pouria Jamali](https://github.com/pouriajamali).
Copyright (c) 2026 Pouria Jamali. MIT; dependency notices are preserved.

These are the four exact, locally tested and hash-approved delivery files.
See [SHA256SUMS.txt](SHA256SUMS.txt) and [packages.json](packages.json) for byte
counts, SHA-256 values and embedded manifest hashes.

| File | Scope |
| --- | --- |
| [Source ZIP](proof-scope-gallery-1.0.0-source.zip) | Audited current source, no Git history, native binaries, model weights or private handoff |
| [CMP-06 ZIP](proof-scope-gallery-cmp06-0.1.0.zip) | Compatible Node receipt/verifier contract and frozen public-key examples |
| [Core npm tarball](proof-scope-gallery-1.0.0.tgz) | Core JS distribution; this is not an npm registry publication |
| [Windows x64 runtime overlay](proof-scope-gallery-1.0.0-windows-x64-runtime.zip) | Pinned existing native Ledger/G2 wrapper and jose, with original notices; no model or interpreter |

Core requirements: Node.js >=22.14 and jose6.2.18. Full integration additionally
requires Python3.13/SQLite>=3.37, Windows x64, installed .NET10 runtime and the
supplied hash-checked overlay. Extract source, then use its
`tools/install_runtime.py` to verify/install the overlay; follow the source
README for the core and bounded local consumer tests.

The receipt/profile remain 0.1.0. Signature validity, request binding, issuer
service assertions, quality, authority and settlement remain distinct. Nonce
replay protection is one-process memory only; persisted LAB charge idempotence is
a separate producer property. No real funds, general VC certification, external
audit, distributed replay guarantee or model computation proof is claimed.

Local validation recorded 52 Node tests, 12 integration test functions (including
49 actual LI.FI and 19 actual CCTP producer cases), six CMP-06 vectors and fresh
directory/package reproduction. The fixed small-model pilot was negative; it
has no decision authority. CI is prohibited and is not a publication requirement
for this delivery. No workflow, tag, PR, dispatch or hosted CI is introduced here.
