# Attribution and dependency notices

Author / Maintainer: **Pouria Jamali** — https://github.com/pouriajamali

Project-authored work: Copyright (c) 2026 Pouria Jamali, SPDX-License-Identifier: MIT.
This is authorship attribution, not a claim of cryptographically signed commits.

The unchanged VC verifier (`src/profile.mjs`) and original fixture/receipt shapes
are compatible with accepted G6 commit `36f2cb3cb08e5a594cc0b34e7568f60d5cebdaa8`.
Package version 1.0.0 does not rename the profile/receipt versions (both 0.1.0).

`jose` 6.2.18 is MIT, copyright Filip Skokan. Its original license is retained in
the installed dependency, lockfile integrity is pinned, and it is not relabelled
as new G6 code. Source: https://github.com/panva/jose/tree/v6.2.18

`vendor/g2` contains selected unchanged public G2 source, invented fixtures and
contracts from commit `5a37c19f0338190fedb4690d9bc90519b88e72cd` (MIT; Pouria Jamali).
Original license/notices are preserved under `vendor/g2/LICENSE`, and every file
is pinned by `vendor/pins.json`. The bounded Windows Job launcher is reused from
that public source; G6's worker and outputs are separate. G6 does not rewrite its
financial coordinator or native ledger.

The optional local native runtime reuses the accepted .NET TraceCli wrapper and
Financial Reconciliation Ledger v0.1.0-preview.3, commit
`36cfa2f042a50b2bffa9680dca09dd1d311fa430`. Original native project LICENSE,
NOTICE, PROVENANCE, .NET runtime LICENSE and THIRD-PARTY-NOTICES are retained in
the runtime archive. Source: https://github.com/pouriajamali/financial-reconciliation-ledger

The bounded advisory pilot used existing SmolLM2-135M-Instruct Q4_K_M weights
(Apache-2.0) and llama.cpp's official Windows CPU engine (MIT); model/engine
hashes and budget are frozen with the experiment. Weights and engine binaries
are not in the product source/npm package. Original OpenMP notices are retained
in the local engine. Sources:
https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct and
https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF/tree/09816acd5d99df7be770d85ea30822623dab342c
and https://github.com/ggml-org/llama.cpp

No private handoff, employer data, original resume, ledger of real funds, model
private input or real signing private key is included. Synthetic demo private
keys are generated ephemerally and are not saved in artifacts.
