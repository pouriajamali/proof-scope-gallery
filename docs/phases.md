# G6 / CMP-06 bounded delivery closure, 2026-12-04

Author / Maintainer: [Pouria Jamali](https://github.com/pouriajamali).

| Phase | Current evidence |
| --- | --- |
| P0 | One existing VC/JWS profile and explicit supported/unsupported claims; no new cryptography |
| P1 | Real jose verification and independent native API cross-check; frozen valid/tampered/wrong-binding/unsupported corpus |
| P2 | Runnable CLI, 8-case exact public-witness replay, 11-case security HTML and actual producer consumer gallery |
| P3 | Actual G6-owned CMP-02 LAB1.0 and CMP-03 LI.FI/CCTP producer acceptance; versioned CMP-06 bundle; G3 same-owner consumption evidence |
| P4 | Preregistered bounded local model pilot completed with negative result; deterministic authority retained |
| P5 | Trust/expiry/rotation/revocation/domain/binding/replay cases in core, CLI and actual local consumer; conservative UNKNOWN/HOLD recovery |
| P6 | Current source, licenses/attribution, packages, hashes, bounded tests and clean-directory reproduction; no unjustified second profile |

These close the owner-controlled technical scope, not outside adoption, an audit,
market demand, production security or a distributed replay guarantee. Public
publication/retrieval is separately recorded, never inferred from a local ZIP.
No hosted CI is permitted or run; old CI links in Git history are historical only.

CMP-06 retains profile/receipt0.1.0 and jose6.2.18; G3 consumed that accepted
contract at `2d8ccd8cf4f411ee80427ed03cb14038ba5865c4`. This real internal consumer
satisfies the internal-use evidence gate. It does not justify a second profile
without a specific user need. G2's CMP-06 acceptance remains a separate unverified
gate; G6 does not edit or certify G2/G3 work.

For CMP-02/03, G2 retains all ownership/P0-P6 decisions. G6 accepts only the fixed
provided LAB and LI.FI/CCTP versions. It does not inherit every producer phase as
its own work or claim all protocols. Actual G6 positives/negatives and evidence
retention are in [integration](integration.md), including receipt identity and
native units, response-loss recovery, unknowns, runtime pins and limitations.

Previous November phase reports, deferred states and CI observations remain
unchanged as dated evidence. The new task resolves local runtime, consumer and
pilot gaps; it does not rewrite those earlier observations as completed then.
