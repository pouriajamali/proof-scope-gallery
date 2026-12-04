# CMP-06 receipt contract 0.1.0 — G6 delivery 1.0.0

Author / Maintainer: [Pouria Jamali](https://github.com/pouriajamali). MIT.

The profile remains `vc-jws-eddsa-receipt/0.1.0`, the signed receipt
`service-receipt/0.1.0`, and the existing verifier dependency `jose` 6.2.18.
The authoritative `src/profile.mjs` bytes are unchanged from accepted commit
`36f2cb3cb08e5a594cc0b34e7568f60d5cebdaa8`; module packaging is now version 1.0.0.

```sh
npm ci --ignore-scripts
node tools/check_contract.mjs
# A trusted local operator supplies the envelope, expected context, public keys and clock:
node src/cli.mjs --verify operator-proof.json
node src/cli.mjs --once-batch operator-proof-array.json
```

The exported public envelope is the same one consumed by G3: token, expected,
now, claim=output-binding, outputBase64, trustedKeys (public Ed25519 JWKs plus
issuer/key policy). Schema files document the representation; runtime checks are
the authority. Private JWK material is rejected. Import keys from a trusted
operator configuration, never from an agent-selected witness in a real service.

`cases.json` contains frozen newly generated synthetic signatures, public keys
and positive/negative examples with fixed historical clocks. They are test data,
not proof of an externally authenticated issuer. No private key is included.

`verifyReceipt` is stateless. `verifyOnce` / `--once-batch` consumes nonce identity
inside one process-local bounded memory store only. Restart and multiple
processes are not protected by that store. G3 supplies its own consumer storage
and enforcement. This contract never grants payment, policy or tool authority.

G3 accepted this profile at public commit
`2d8ccd8cf4f411ee80427ed03cb14038ba5865c4`; its acceptance is internal same-owner
consumer evidence, not independent outside adoption. The pinned G2 producer
does not execute the CMP-06 verifier: its synthetic service declarations remain
distinct. No new G2 adoption is claimed or caused by this package.

Execution is issuer-asserted; quality, data rights, global identity, real
settlement and GPU/TEE/ZK computation are not established. See the profile and
trust boundary documentation for exact supported claims and required inputs.
