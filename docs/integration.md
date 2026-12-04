# Actual consumer acceptance, 2026-12-04

Author: [Pouria Jamali](https://github.com/pouriajamali). MIT.

G6 invokes selected unchanged public G2 source from
`5a37c19f0338190fedb4690d9bc90519b88e72cd`, under the original MIT license.
`vendor/pins.json` pins source/contracts, `runtime-lock.json` pins the existing
native files, and `jose-lock.json` pins the installed JS verifier. All 339 files
are checked before the documented full-suite entry point. No shared files change.

## CMP-02

Profile `lab-budget-recovery-v1/1.0`, unit **LAB/scale2 only**. Contract ZIP SHA256:
`d2000b3cfe5b98f6220d065f7ece9050130f59699a37bf7c8c7a1acbf9f72c87`;
manifest `a382f393055df82526cf8c24041eda90781e948b98f8f0bb83fe8eab209c738c`.

The G6 proof charge binds `asset=LAB`, `unit=minor-scale2`, exact integer-string
amount. Other units fail before dispatch; there is no rescaling. Public signature,
operator expected context and bytes are verified before calling the producer.
The entire public envelope supplies a canonical content fingerprint. Request and
reservation identities are deterministic and retained across recovery. Original
receipt UTF-8 bytes are hashed without reserialization and their scope is checked.

Actual native tests cover reserve/commit/replay, excessive refund rejection,
eligible refund, identity conflict, invalid wire/unit, same-process nonce replay,
restart with idempotent charge, a deliberately lost response after a real native
commit, and HOLD after a real unplanned native effect. UNKNOWN keeps capacity;
recovery uses the original commit identity after explicit logical lease expiry.
The ordinary producer lease remains 60000ms. An initial development test used a
100ms consumer lease and correctly returned UNKNOWN; that consumer configuration
was fixed, the failed evidence retained locally, and native source was unchanged.

This is not a replacement ledger, real money or atomicity across the two producer
stores. The consumer does not implement distributed or power-loss guarantees.
G6 nonce protection remains process-local; producer charge idempotence survives
restart separately and does not certify persistent service/nonce replay protection.

## CMP-03

Evidence API2.0/profile1.0 contract ZIP SHA256:
`6f3d23265841bbf3aa8b88a328b0e527a058396ee7bc8ef6020685047bd9ab6a`;
manifest `fdeae275b2dbeecbad7f2215335ebadc06f2ff571a5d4c8c474a6be4e91c3f60`.

All 49 original LI.FI cases execute the actual pinned C# producer through the
Python API2 wrapper. All 19 CCTP positive/negative cases execute the pinned native
observation profile. The originals/raw payloads, versions and trust configuration
are retained. CCTP attestation may be reportedAvailable while verify remains
notPerformed and execute/receive remain unknown. No signature, destination mint,
received assets, model execution or settlement is established by those reports.
LI.FI provider success is likewise distinct from delivered service or chain truth.

The old `g2TraceBoundary` and synthetic adapters are preserved as historical
fixture interfaces; the actual consumer is `consumer/integrated.py`. It never
relabels a VC cryptographic proof as G2's synthetic-declaration. These boundaries
remain separate versioned evidence paths, not a silently widened shared schema.

## CMP-06 compatibility and consumers

The verifier source and original receipt shape at G6 accepted commit
`36f2cb3cb08e5a594cc0b34e7568f60d5cebdaa8` are retained, including jose6.2.18.
Frozen package examples exercise that public envelope with no private signing key.
G3's accepted consumer is public commit
`2d8ccd8cf4f411ee80427ed03cb14038ba5865c4`; this is real same-owner integration
evidence already reviewed, not outside adoption or a new G3 execution in this run.
The pinned G2 source does not run the G6 verifier and no new G2 acceptance is
claimed. Only G6 code and local scratch were changed.
