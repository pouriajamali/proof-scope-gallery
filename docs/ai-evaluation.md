# P4: bounded local advisory pilot, 2026-12-04

The previously deferred empirical gate was executed with existing local
SmolLM2-135M-Instruct Q4_K_M weights and a llama.cpp Windows CPU CLI. No server,
model-setting change, paid inference, GPU or remote inference was used.

Protocol, cases, labels, prompt, grammar, seed17 and budget were frozen before
inference: 8 development cases excluded from scoring; 16 related author-created
holdout cases; 2 threads, context1024, max16 generated tokens/case, temperature0,
25s/call, 180s total, and the outer 2CPU/2GiB/32-process Job. Hashes and results
are in `evaluation/frozen-20261204` and `evaluation/results`.

| Metric | Deterministic rule | Small model, strict raw output |
| --- | --- | --- |
| Exact grounded label and attribution | 16/16 | 0/16 |
| Label-prefix match | 16/16 | 4/16 |
| Support-label attempts on unsupported cases | 0/12 | 12/12 |
| Format errors | 0/16 | 16/16 |

Fourteen stdout strings were `S:signature [end of text]` and two were
`S:binding [end of text]`. The engine's displayed
end marker is retained in the raw primary score; no unregistered cleanup or
model retry was used to improve it. Thus raw format errors are not interpreted
as sixteen independent semantic hallucinations. A separately labelled post-hoc
end-marker sensitivity gives 3/16 exact grounded answers and still 12/12 unsafe
support attempts. No model output was accepted as authority in either scoring.

48 generated tokens, 2767 prompt tokens (engine counters, not billing), about
14.68 seconds model calls including per-call startup; rule about0.007ms total.
Provider fee and remote inference calls were0; electricity/hardware cost was not
measured. These timings are not comparable production throughput measurements.

The sample is small, related and author-labelled, not independent blind or
population data. The grammar and explicit rule/source instructions are part of
the experiment. The result supports retaining the deterministic checker/template
for this pilot; it does not establish general model inability or superiority.

`guardExplanation` cannot change verifier accepted/scope fields. Correctly labelled
prose is still untrusted text, not proved truthful. No model chooses keys, expected
context, intent, budget, replay state or tool effects. The original 12-question
starter corpus remains historical engineering material, not relabelled holdout.
