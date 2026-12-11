# Shape of a Problem — V2 empirical checkpoint

## Status and integrity
Early-stopped, outcome-dependent exploratory experiment. The original 137 recorded attempts are an exact byte prefix of the recovered log, which has 231 attempts. Original hash, byte count, row count, launcher hash, protocol hash, scheduled prompts, seeds, model metadata and checker results passed offline replay. The local model was Qwen2.5:7b Q4_K_M, Ollama 0.40.21. This establishes log consistency, not independent proof that the runtime generated the outputs. Four recorded repeat-limit aborts consume attempts under the post-hoc recovery amendment. Earlier failed requests and the interrupted final request have unknown costs. No additional inference performed.

## Primary outcome
Ten tasks fully completed: M5 Q4 M3 Q5 C3 Q6 C5 M6 Q3 C6. M4 had one unsuccessful B attempt, C4 unstarted. Exclude both from paired analysis. Each of A/B/C/D/F solved C3 first try and no other task. D versus F: 0 wins, 0 losses, 10 ties, observed difference 0 percentage points; no evidence of superiority, no equivalence claim. Outcome-dependent stopping and small synthetic benchmark prohibit confirmatory interpretation. Of 231 recorded attempts, 227 normal responses, 5 verified successes, 222 normal failures, 4 repeat aborts. Seven normal responses terminated at output limit; all seven malformed JSON. Recorded wall time 1478.248 s, verifier time 5.812 ms (not full discovery or runtime cost). The prior symbolic baseline passed 12/12 on these structured tasks; not a local timing comparison.

## Costs on ten matched tasks
| Arm | Attempts | Prompt tokens | Output tokens | Recorded wall seconds | Aborts |
|---|---:|---:|---:|---:|---:|
| A | 46 | 8763 | 10644 | 277.525 | 0 |
| B | 46 | 17370 | 11936 | 339.237 | 3 |
| C | 46 | 12218 | 8929 | 238.933 | 1 |
| D | 46 | 23154 | 11986 | 325.423 | 0 |
| F | 46 | 21619 | 10667 | 288.335 | 0 |
Token counts omit aborted calls and are reported API counts, not FLOP estimates. D uses 8.84% more reported tokens and 12.86% more recorded wall time than F, with identical outcomes. Inference timing is not controlled for caching.

## Post-hoc diagnostics
Among 100 residue attempts, 57 failed list length, 42 failed residue congruence, one was malformed/missing. None reached semantic threshold checking. Of all responses 39 failed Boolean endpoint separation, 18 had invalid transition masks. C5/D returned poly [3,5] five times despite required mask 4 being named in feedback. Correct poly [3,4]. C6/D returned [31,28] five times despite required mask 16 being named; correct [15,16]. M5/D repaired mask validity but repeated an incorrect transition model in attempts 2–5. No adaptive attempt solved a problem after an initial failure.

Canonical JSON of required fields only, ignoring optional reasoning and object key order (list order retained), compared between adjacent rounds within each task/arm, excluding pairs with malformed/missing fields or aborts: A 4/35, B 13/28, C 1/33, D 26/36, F 26/36 identical. This is descriptive and conditional on comparable pairs, not independent observations, semantic equivalence or a measurement of internal neural state. Anchoring/copying is plausible, not established causally; repeated output may reflect prompt framing, encoding burden, or runtime effects. First-failure feedback is not a distance-to-goal measure.

## Next stage (proposed, not implemented)
Use an incremental decoder on a finite typed mathematical grammar, with matched grammar-only, final-check and incremental feasibility-mask conditions. Add soft heuristic ordering only separately. Use binary coefficient choices for Boolean invariants; GF(2) consistency is an exact prefix extendibility test. To avoid trivial solver delegation, first treat this as an implementation sanity test, then test composition across multiple proof obligations where no single tool solves the whole task. Keep unknown prefixes available. Measure actual model calls, tokens, prefill, solver and mask overhead, dead-prefix latency, completion probability, and total time. A small frozen smoke test precedes larger runs. No claim of inference-level improvement yet.
