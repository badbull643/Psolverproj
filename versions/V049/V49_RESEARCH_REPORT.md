# V49 | Giving Qwen a different job

The Shape of a Problem · 12 December 2026

**The local Qwen tool is back in active development.** The original V7 code and logs were recovered. The new Windows pilot asks the same model to reconstruct proofs from checked consequences. Only the historical ranking responses are real model data so far. The new generation mode has not run against Qwen here.

## What was recovered

V7_original.zip is the unchanged results checkpoint nested in the V25 archive. All internal hashes passed. Its rank.py, engine.py and decision protocol match the recorded manifest. The original audit rebuilt all 26 prompt hashes and two-order aggregates, checked 13 decisions and independently enumerated 1,302,528 affine candidates for their viability labels. The V7 runner read the Qwen2.5 7B model layer from Ollama storage through llama-cpp-python 0.3.4 on Windows Python 3.12.10 with GPU layers −1. It scored digit logits with a reset before each prompt. Its recorded GGUF SHA-256 is

    2bada8a7450677000f678be90653b85d364de7db25eb5ea54136ada5f3933730

The original weights were unavailable for inspection here. The new runner verifies their actual bytes locally. Earlier V2, V4 and V5-F development pilots retained in project history had zero complete proofs among 48 outputs. Those are different experiments from V7.

## New evidence from old responses

We asked how much work follows a ranking decision. For each archived residual, force the chosen feature in and remove its effect from the parity target. Decrease the remaining allowance by one. Run V7's raw exact search with ordinary parity gain. Only after a proved exclusion, restart with that feature forbidden and the original target and allowance. These two cases cover every feasible support. Unknown never authorises exclusion. Each policy received 300,000 abstract search units per residual across both attempts. Every answer was rechecked against the original target, feature mask and budget.

| First pick | First branch solved | Eventually solved | Subsequent work | Replay search ms | Archived ranking ms |
|---|---:|---:|---:|---:|---:|
| Lowest index | 6 | 13 | 219,916 | 83.7 | unmeasured |
| Parity gain | 9 | 13 | 184,312 | 70.1 | unmeasured |
| Qwen, two orders | 6 | 13 | 234,551 | 88.4 | 27,692.7 |
| Lookahead 3,000 | 11 | 13 | 163,614 | 60.4 | 44.3 |
| Lookahead 10,000 | 12 | 13 | 145,711 | 54.0 | 132.5 |
| Lookahead 30,000 | 13 | 13 | 80,202 | 28.7 | 230.2 |

The Qwen selection incurred 27.3% more downstream work than parity gain. It saved work on four decisions, tied on four and cost more on five. H09 saved 17,903 units while H06 cost 35,667 extra. Searching just the wrong first branch can outweigh several successes. Ranking only once per residual is a limited test. No model was queried at deeper nodes.

These are retrospective comparisons on 13 selected, previously analysed states. The implementation charges its own scans, scores, propagation, setup and branches. Units are proxies. Ranking overhead is separate, and the original 19,356 prompt tokens and timings came from different hardware. There is no matched speed claim. The most expensive lookahead achieved the lowest downstream work, which does not imply the lowest total cost.

## Proof pilot and mathematical assistance

The kit generates six systems with eight bits, five independent equations modulo two and a nonzero right side. Find the minimum number of ones and prove it. There are eight feasible assignments per system. Seed 490071 fixes the unfiltered development set. The input is already formalised. No target weight, proof or chosen useful equation is passed into the assistance generator.

A subset of equations gives a new equation by adding both sides modulo two. The surviving variables form its support. If its right side is one, at least one of those variables must be one. Disjoint such supports require distinct ones. This converts a derived object into a necessary-information lower bound. Overlapping supports cannot simply be counted. A matching assignment is still needed.

The three conditions use the same task statement and system message.

- Minimal receives the problem alone.
- Conventional constructs all 31 nonempty sums and supplies five equations forming a reduced pivot basis, with their derivations. This makes the three free variables accessible to ordinary enumeration.
- Structural constructs the same 31 sums, takes short disjoint odd supports greedily and fills remaining slots with short consequences, also with provenance.

Both assisted prompts use identical instructions, five rows and no named strategy. Every supplied consequence is independently checked by coefficient and right-side sums. The structural selection need not span the original constraints. Every prompt retains all original equations. The checker also tested every supplied equation against all feasible assignments and rejected a flipped right side in each assisted record.

## Diagnostic limitations before inference

| Problem | True minimum | Best disjoint count in conventional hints | In structural hints | Assignments satisfying structural hints alone |
|---|---:|---:|---:|---:|
| P1 | 2 | 2 | 2 | 16 |
| P2 | 1 | 1 | 1 | 16 |
| P3 | 2 | 2 | 2 | 16 |
| P4 | 2 | 1 | 2 | 8 |
| P5 | 3 | 3 | 3 | 8 |
| P6 | 2 | 1 | 2 | 16 |

The conventional basis always preserves all eight feasible assignments. It also exposes a tight disjoint bound in four problems. Structural hints do so in six but admit extra assignments in four. These are properties of the hint sets, **not Qwen scores**. They create a concrete opportunity to check if the model mistakenly validates a witness using only partial information. The symbolic verifier enumerates 256 assignments per task, so direct computation already solves these small cases. The research target is proof reconstruction. This narrow pilot does not measure automatic encoding, fresh competition performance or general mathematical invention.

## Execution contract

The new qwen49.py uses the historical loader conventions and replaces digit selection with completion from explicitly tokenised ChatML. See the [llama-cpp-python completion interface](https://llama-cpp-python.readthedocs.io/en/latest/api-reference/). The installed historical backend still needs a live compatibility check. No downloads or cloud inference occur in the runner.

One attempt per condition, fixed shuffled order, model reset, no response history, temperature zero, seed 4901, context 4096, maximum 1,280 generated tokens each, maximum 23,040 across 18 requests. Overlong inputs are rejected. The same token ceiling does not imply equal prompt length or computation. Both assisted arms enumerate the same pool, but selection effort varies. Per-request logs retain prompt digest, token counts, construction, tokenisation and model time, finish reason and failures. Setup includes loading, hashing and preparing all prompts, so its timing overlaps the recorded preparation breakdown. Failures count as no proof. A process interrupted before saving can repeat a request. The lock checks accidental drift, not malicious editing.

Grade completion blind to arm using BLIND.zip, retaining all partial proofs and failures. The CSV analysis reports paired discordances and raw totals. Arm identity can sometimes be inferred from an answer. A six-problem pilot is descriptive only. Formal N155 still requires independently curated eligible tasks, frozen model and budgets, matched controls and independent grading. No human pilot was run.

## What has actually been tested

Python offline tests passed on Linux. The historical replay, code lock, six mathematical audits, damaged hint rejection, wrong weight rejection, resume prefix checks, blind export layout and CSV validation ran. Bookkeeping tests used missing records only, with no simulated model responses. The local check stopped before inference because the Ollama manifest was absent. The workspace also lacked llama_cpp and the model bytes. Windows launchers and live model generation remain untested. The first operational milestone is a successful local check and a single locked pilot. Preserve this version before revising any method.
