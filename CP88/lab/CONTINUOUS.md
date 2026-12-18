# PSolver | A persistent B workspace

This standalone checkpoint starts with a flat grammar and the previously acquired C1 definition. It imports no editor bank, previous answers, target equations or learned selector. It solves two kinds of finite task in the same CP85 B arena, remembers tested objects separately from their outcomes, and rechecks every proposed answer in the new context. It does not implement an unrestricted mathematical language or sustained recursive self-improvement.

## Running it

Use Python 3.12 and the standard library. From the extracted directory run

    python3 continue_lab.py demo_tasks.json new_state.json
    python3 continue_lab.py demo_tasks.json next_state.json --state continuous_state.json

The first starts fresh. The second appends two tasks to the supplied 120-event snapshot. Use --steps 1 to stop after one completed task. To resume pending work without adding anything, supply a JSON file containing []. Use a new output filename to keep earlier states. Snapshots are trusted local data. Loading checks the root, seed, definition and successful answers. It does not authenticate arbitrary files. This is a boundary between completed tasks, not a mid-instruction checkpoint. The separate retry scheduler uses history to continue a previously missed task.

Input is a JSON array. A separate request has kind "separate", table and other. A fit request has kind "fit", table and outputs. Each operation table uses consecutive integers from zero and is square and total. Outputs give the desired value on all triples in lexicographic order, last coordinate fastest. A null answer records an exhausted attempt. Universal equations hold on individual finite tables. No such equation is admitted as a general mathematical axiom.

## What persisted

CP85 Arena interning and pack/unpack already implemented a portable graph of B objects. CP86 integrated Campaign supplied a precedent for receipts and restoration but its train method expects a new history. The new Session allows repeated additions, restores pending tasks, and rebuilds the retrieval index from the event graph. A separate Python process resumed after 53 tasks with 67 pending. Its final serialized state was identical to the uninterrupted state. checkpoint_test.py replays every original shared-arm trial, checks edit outputs and source links, and rejects a changed target paired with an old answer.

Each event links its task to individual tested candidates, observations or mismatch witnesses, generator changes, a verified answer or a miss, and counters. Retrieval is newest occurrence first with a cap of 24 direct proposals and four successful editor scripts. No specific laws are favoured. The host supplies these rules and the compatible types. Terms may flow from equations to function synthesis. A bare term cannot directly answer an equation request. Programs can be reused in either direction. Search begins again from the initial grammar, with proposed changes applied locally. The workspace retains scripts and grammars, rather than permanently adopting every change. The compiler memoizes deterministic enumerations for all arms. This cache is not learned state.

## Primary study

There were 60 requests generated from mixed observation groups by the earlier World.ask, interleaved with 60 complete-table function synthesis problems. Input sizes ranged from four to seven elements. The generator of fit tasks selected a random two-application expression over three arguments and supplied only its output table. Selected conflicts were fixed across arms. These are constructed tasks and some operation families overlap earlier studies. Primary protocol 584c61f preceded the results at e886b2c.

Each task had at most 96 distinct candidate checks including retrieval, the starter grammar plus eleven edited grammars, at most three primitive edits per script and two applications per generated term. Each separating answer was independently checked on both tables. Each synthesis answer was checked on every input triple. Earlier successes and failed candidates never bypassed checking.

| Original-order memory | Solved of 120 | Tests | Operation table reads |
|---|---:|---:|---:|
| No reuse | 103 | 5,400 | 167,618 |
| Final answers | 103 | 3,844 | 143,730 |
| Answers and intermediate candidates | 103 | 4,088 | 147,785 |
| Shared candidates and editing programs | 103 | 4,659 | 153,919 |
| Same memory separated by task kind | 103 | 3,996 | 147,255 |

Every arm missed the same 17 separation tasks in all three orders. Answers alone saved 28.8% of original-order tests. Shared memory produced 40 successful uses with an immediate source from the opposite task kind. Of these, 14 were subexpressions and 26 came through editor programs. An attributed use is not proof that it was essential. The isolated control spent fewer tests than full sharing. No reason to promote unconditional retrieval of all past work.

### Inspecting an actual transfer

Numbering tasks from one, task 11 exhausted 96 candidates without finding a distinguishing equation. One expression in that failed work was F(F(p1,p2),p1). The very next task required a function whose complete output table matched this expression. It was accepted after 13 checks in the shared arm versus 37 fresh. The answer was verified under the new operation. The same mechanism used subexpressions from missed requests on tasks 14, 36 and 102. See zero-based rows 10 and 11 of campaign_results.json and the corresponding events in continuous_state.json.

## Follow-up on unused budget

After observing equal first-pass coverage, we froze CONTINUATION_PROTOCOL.md. Queue misses in first-occurrence order, skip exact prior tests on the same problem and give each at most 96 more distinct tests per turn. Local continuation is available even to the no-transfer control. At the campaign limit of 5,400 tests, equal to the fresh first pass, results were

| Memory | Original | Reverse | Shuffled |
|---|---:|---:|---:|
| No reuse | 103 | 103 | 103 |
| Final answers | 112 | 110 | 112 |
| Answers and intermediate candidates | 110 | 110 | 110 |
| Shared candidates and programs | 111 | 104 | 105 |
| Isolated by task kind | 112 | 110 | 107 |

At a 9,600-test allowance every arm reached 119 and ran out of new eligible checks. Original-order answers took 6,647 tests and fresh took 9,115. The remaining pair matched the earlier residual.json example. A separate diagnostic raised the size limit to three applications per term and found a separating equation after inspecting 110 terms. Writing q=F(F(x,y),z), the equation was F(q,x)=F(q,y). This was outside the primary protocol. The engine did not autonomously change the budget.

A candidate test is a distinct equation or term tried within one request. These are unequal units of work. The limits do not include task generation, memory indexing, duplicate visits, validation, checkpoint I/O or the time used to scan history. Counts for candidate visits, operation reads, prior tests and receipt scans are retained where measured. No wall-clock speedup claim follows. The three orders reuse the same tasks.

## Live question generation

A separate diagnostic regenerates conflicts at every step. It uses closure implying transitivity as the finite label. For each operation check the truth vector of available universal equations. In a group having identical observations but both labels, the minority count is the minimum number of mistakes forced by using only that vector. Summing these counts gives the empirical ambiguity reported here. It is not a measured classifier error or a general theorem.

The first run moved to a new pair after each short attempt. It made no improvement on any panel. A post hoc rerun continued a miss before moving on, using the same maximum eight slices per panel, each capped at 96 checks. The actual number of checks differed. Only verified separating equations are used as new observations, and their truth is recomputed for every table.

| Table size | Tables | Initial ambiguity | After checking previous equations | After local work | Additional observation reads |
|---|---:|---:|---:|---:|---:|
| 4 | 4,096 | 353 | 353 | 313 | 609,600 |
| 5 | 1,926 | 268 | 230 | 3 | 1,149,108 |
| 6 | 128 | 17 | 0 | 0 | 295,104 |

The sixth-order panel needed no additional discovery requests, but replay still required 295,104 table reads. The learned observations separated the known labels on that finite sample. This is a diagnostic of information sufficiency, not unseen-label prediction. The original non-resuming run and follow-up are in live.json and live_resumed.json.

## Reproduction and scope

Run python3 campaign_trial.py, python3 continuation.py, python3 checkpoint_test.py and python3 live_loop.py. Records are compared against regenerated data. See CONTINUOUS_PROTOCOL.md and CONTINUATION_PROTOCOL.md for controls. Keep REUSE.md and earlier reports for historical results, implementation limits and previous suites. This experiment adds B01/B02 portable state, B03 queued tasks, I07 generated conflicts, G05/S01 composition and editor reuse, R01 task-boundary restoration and R03 replay. Unsuccessful ideas remain available as proposals. New domain semantics, the queue schedule, compatibility tests, the checker, registry and edit language are supplied. The integrated engine and upstream repository are unchanged.
