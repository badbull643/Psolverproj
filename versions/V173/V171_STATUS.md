# V171 — checked proof obligations and prospective scaling

**Positive conditional solver result; not a general improvement.** Exact checked closure on all 12 decomposable paired runs versus 3/12 V166; random and connected results unchanged. V171 is a separate opt-in candidate, not merged or promoted. V166 older-policy comparison provides limited evidence of scale-dependent utility.

Parent final V170 ce8012f726b15c99cb2a16fccb9bf08825afab8a. Actual prospective source freeze 7f0738eeeb5b5eaf48dc4a7bccdfe4809a5d3f89; 256 local source/input Git blob identities independently matched the frozen tree. No refreeze or post-freeze change to measured code or cases. The source manifest covers the prospective STATUS placeholder; final report replaces it after measurement (freeze commit retains exact original).

## Mathematical change

Derive two strict checked threshold obligations from the actual interval [L,U]: feasible witness >= L+1 and proof of upper <= U-1. Opposite out-of-range thresholds are excluded by the interval; empty improvement set if exact. For offered root covers, prove admissible upper/lower envelopes by disjoint conflict packing and feasible deletion witnesses, retaining fixed cached upper bounds. A route is excluded only for its fixed local acquisition and target, not all mathematical solutions. A guaranteed route would use already-existing exact local table tasks at bounded de-duplicated cost, chosen via finite T minimum; fallback otherwise. Provisional branch upper is a comparison target, not mathematical evidence.

New preflight discovers exact independent connected components of a normalized conflict hypergraph. A strictly descending partition gives a denominator-one existing coverage certificate. For each exact induced positional relation, acquire its local table once via existing task population; recover a witness by table-preserving deletions. Concatenate component witnesses, check global feasibility, seal the existing DAG with exact sum bound. No new certificate acceptance rule. No external optimum or partition. Explicit supplied adapters are enumerated in HARDCODED.md.

## Frozen scale matrix

Three sizes (36, 60, 84), three proxy budgets (64k, 192k, 576k); random constant expected degree, periodic connected, interleaved decomposable (alternating two seeded connected 12-vertex patterns). One seed at all budgets plus second seed at middle budget, 36 paired runs per arm and 18 additional V163 runs at 192k = 90. 18 unique graphs (some repeated across horizons). No training or refit. Independent certificate replay for all 90; 18 exact trajectory reruns and 172 scoped regression tests pass. Two inherited regression exclusions as in V170; full repository verifier not run.

| Family | V166 exact | V171 exact | V166 sum gap | V171 sum gap | V166 paid | V171 paid | V166 wall s | V171 wall s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Random | 1/12 | 1/12 | 81 | 81 | 2706570 | 2706570 | 10.266 | 10.695 |
| Connected | 12/12 | 12/12 | 0 | 0 | 189832 | 189832 | 0.531 | 0.582 |
| Decomposable | 3/12 | 12/12 | 37 | 0 | 2438755 | 199488 | 6.021 | 0.567 |
| Total | 16/36 | 25/36 | 118 | 81 | 5335157 | 3095890 | 16.818 | 11.843 |

Nine strict gap improvements / 27 ties / zero regressions. All 12 decomposable runs use less paid proxy (3 ties in gap). Aggregate paid -41.97%, gap -31.36%, wall -29.58% (single noisy wall observation per primary run, concurrent regression during first portion); decomposable paid -91.82%, wall -90.59%. Connected and random proxy/checked intervals identical; added meta overhead on those families. External replay proxy total 1,796,176 vs 1,062,176 (separate from paid proxy). V171 table entries 102512, reused names 36, search nodes 32307 vs V166 4224/0/59259. Decomposable entries 8192 each (two unique 4096-entry tables), internal replay same, 1/3/5 reused patterns per run at n=36/60/84. Witness recovery charged; component scans 438096, additional induced scans 8880, route edge operations 9010 reported separately, not proportional full CPU charge. V171 generated 220 unique term tasks across runs; 218 root fallback menus; 42 offered-cover plans **all unresolved** (zero guaranteed or excluded), so the general offered-cover mechanism has no demonstrated behavioral value here. All gains attributable to component preflight.

### First seed, decomposable size × work

| n | cap | V166 interval | V171 interval | V166 paid | V171 paid |
|---:|---:|---|---|---:|---:|
| 36 | 64000 | [15,16] | [15,15] | 63992 | 16514 |
| 36 | 192000 | [15,15] | [15,15] | 122088 | 16514 |
| 36 | 576000 | [15,15] | [15,15] | 122088 | 16514 |
| 60 | 64000 | [25,30] | [25,25] | 63964 | 16628 |
| 60 | 192000 | [25,27] | [25,25] | 191968 | 16628 |
| 60 | 576000 | [25,27] | [25,25] | 575970 | 16628 |
| 84 | 64000 | [34,42] | [35,35] | 63949 | 16728 |
| 84 | 192000 | [34,39] | [35,35] | 191984 | 16728 |
| 84 | 576000 | [34,38] | [35,35] | 575941 | 16728 |

The first-seed 84-vertex case is proven below 17k by V171 but unresolved by V166 at 576k. This is a resource/structure advantage, not a claim of superpolynomial separation. Two repeating local positional patterns deliberately hold unique exact local work constant; graph scanning does increase with size. At 192k the two independent seeds per size give:

| Size | V163 sum gap | V166 sum gap | V171 sum gap | V163 paid | V166 paid | V171 paid |
|---:|---:|---:|---:|---:|---:|---:|
|36|1|4|4|571913|660771|488881|
|60|19|16|12|775863|760102|409388|
|84|39|35|22|779018|779016|428517|

The V166-vs-V163 reversal (worse at 36, better at 60/84) is suggestive evidence of the user's scale hypothesis for older policies, not a controlled causal estimate across problem distributions. Six better gaps, ten ties, two worse across 18 matched middle-cap runs; random-only at 36 sum gaps 1 vs 4, 60 13 vs 12, 84 24 vs 22. Connected periodic family was already easy and not discriminating. Paired comparisons across caps reuse the same first seed, not independent samples. Full raw measurement summary retains all outcomes.

## Interpretation and next gate

Do not promote the general obligation menu policy from neutral results. Keep component exact route opt-in with positive evidence. Next: introduce connected families with controlled separator width, near-decomposable cross-conflicts, heterogeneous and position-permuted patterns, and independent seeds; compare V163/V166 and component-only V171 versus full V171, plus equal end-to-end CPU or explicit meta-cost controls. Larger inputs require an explicit bounded-cap extension beyond max_local=96 rather than silently changing benchmark. Seek reusable conditional subproblem information across separators rather than treating unrelated/overlapping components as independent. Generalize only after verified fresh transfers, preserve failures and proxy-vs-wall distinctions. No source projection, G2/Qwen, blind benchmark, historical full verifier, merge/tag or broad complexity claim.
