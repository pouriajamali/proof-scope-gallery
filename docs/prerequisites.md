# Reproduction prerequisites and packages

Author / Maintainer: [Pouria Jamali](https://github.com/pouriajamali).

* JS core: Node.js >=22.14, npm, pinned jose6.2.18 (npm lockfile integrity).
* Full producer consumer: Python3.13, SQLite>=3.37, Windows x64, installed .NET10
  runtime, unchanged G2 TraceCli/SettlementTrace DLLs and Ledger prepared files.
* Optional AI replay: the separately acquired pinned model and llama.cpp CPU
  archive, not bundled with source/core/native runtime. No provider fee/API key.

`proof-scope-gallery-1.0.0-source.zip` is an audited current source snapshot,
without Git history, books, model weights, private handoff or native binaries.
`proof-scope-gallery-cmp06-0.1.0.zip` is the focused Node verifier/contract package.
`proof-scope-gallery-1.0.0.tgz` is the core npm tarball; it is not a registry publish.
`proof-scope-gallery-1.0.0-windows-x64-runtime.zip` is an optional overlay, with
accepted existing native files and jose, preserving all original notices. It
does not bundle Node, Python, the installed .NET host or a model. No source-only
archive is described as a complete native runtime. Package availability and exact
hashes are recorded by the final delivery manifest; a prepared local asset is not
called a publicly downloaded asset until its public retrieval has been checked.

Install a supplied overlay over the matching extracted source with
`python -B tools/install_runtime.py PATH.zip`; it checks every frozen member before
writing, rejects unsafe paths/hash mismatches and refuses replacement of different
local files. Then run `python -B tools/check_runtime.py`. It installs no global
software. Input acquisition is explicit, not hidden in tests.

G2 source is public at commit `5a37c19f0338190fedb4690d9bc90519b88e72cd`.
The native Ledger dependency is the public
[v0.1.0-preview.3](https://github.com/pouriajamali/financial-reconciliation-ledger/releases/tag/v0.1.0-preview.3)
Windows artifact, source `36cfa2f042a50b2bffa9680dca09dd1d311fa430`, archive SHA256
`91e7bcf8f6b2e3c2480179123623b544837dc356f5719e67677870a2367b668a`.
The accepted TraceCli wrapper can be built from that G2 source with the .NET10 SDK
using its existing project instructions. Only exact matching runtime file hashes
are accepted here; another local build is not silently treated as that binary.

For the full tests, the reused Windows Job launcher caps the owned process tree
at 2 logical CPUs, 2GiB, 32 simultaneous processes and 180 seconds, with suspended
assignment and terminal-process checks. No unbounded fallback or hosted CI exists.
Clean-directory reproduction on this host is not clean-OS or third-party testing.
