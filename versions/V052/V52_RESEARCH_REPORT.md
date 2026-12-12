# V52 · Deriving a useful observation from what an answer must preserve

12 December 2026 · The Shape of a Problem · Model-free results and a local Qwen experiment

**The engine can now construct a measurement from a table of acceptable answers, then verify a rule for using it.** In one voting problem it discovered a way to name a supporter of the winning side without determining which side won. This moves an earlier research idea into the Qwen tool. The model will choose expressions during token generation. No V52 neural inference has run here.

## What the engine discovered

Four voters have weights 3, 1, 3 and 5. Votes are zero or one. The side with greater weight wins, with ties awarded to one. Name **any voter who backed the winner**. The program receives the permissible voter indices for each of the 16 vote patterns. It receives no priority order over supporters, measured quantities, decoder or target length.

On development example vote01, the basic grammar constructs two signals, x2 and (x3 AND NOT x0). For messages 00, 01, 10, 11 it returns voters 3, 1, 0, 2 respectively. All four rules pass exhaustive verification. Raw coordinates alone need three signals. Even arbitrary linear combinations modulo two need three.

An exploratory extension after seeing the first results found a different operation. Suppose the sender can use the first three voters. For each triple, intersect the permissible returns for both possible votes of the fourth voter.

| x0 x1 x2 | Safe voter indices for both values of x3 | Transmit | Return voter |
|---|---|---:|---:|
| 000 | 0, 1, 2 | 0 | 0 |
| 001 | 3 | 1 | 3 |
| 010 | 3 | 1 | 3 |
| 011 | 3 | 1 | 3 |
| 100 | 3 | 1 | 3 |
| 101 | 0, 2 | 0 | 0 |
| 110 | 3 | 1 | 3 |
| 111 | 0, 1, 2 | 0 | 0 |

Every row admits voter 0 or voter 3. The resulting operation has truth table **01111010**. The receiver can safely name voter 3 without either party reading that voter's choice. Zero signals cannot work because the first two rows have no common voter. The code is optimal in transmitted bits. In particular, the winning side need not be recovered.

This outcome illustrates why it matters to keep alternative witnesses available. It is a small, exact example of synthesis within a defined mathematical model. A truth table can hide substantial evaluation cost. We did not derive a new general law of voting.

## From the previous research to executable operations

The [audit of V26–V48](RESEARCH_AUDIT.md) traces every intermediate stage. The primary implementation uses the universal return test of V28, common-answer intersections of V33, joint obligations of V35 and preservation of possible answers from V37. V48 motivates separate construction and verification. The exploratory extension generalises the question behind V41 to a specified finite relation model.

The old V51 engine chose an assignment and proof rows for a preformalised parity problem. V52 takes a new direction. A hidden state x has a nonempty set A(x) of legal labels. A list of fixed binary functions gives the message. The receiver sees only that message. A decoder exists exactly when every message class has a nonempty intersection of allowed labels. One direction follows because a correct decoder must return a member of every set. Conversely, choosing any member of each intersection is a decoder.

### Why the recursive search is exact

Take any unresolved class and delete states while its intersection remains empty. The surviving minimal conflict must be split by some future signal. Otherwise all its states will still share a message and no answer can work. With m possible labels, such a conflict has at most m states. Each indispensable state excludes a label that is present in all other members, and these labels must be distinct.

Each branch selects one candidate that splits the conflict, refines **all** currently unresolved classes and drops classes already admitting a common answer. A resolved class stays resolved under further splitting. Fixed signals can be reordered, so at least one signal from every successful completion can come first. Recursing through those alternatives at increasing length thresholds therefore gives an optimum. Memorising the entire remaining partition is safe for this fixed, additive objective. No earlier selected signal can split a current class. The argument would need revision for adaptive observations, dependencies among signal purchases or priced reuse.

The conventional formulation gives each minimal conflict a set of signals that split it. A solution hits every such set. This connects to [test collection and separation](https://www.sciencedirect.com/science/article/pii/S0022000005000140) and [implicit hitting sets](https://arxiv.org/abs/1102.1472). The V52 contribution is an implementation and comparison of these ideas in the project. No priority claim is made.

### Deriving the operation without a gate list

Given a subset S of input coordinates, intersect all legal answer sets within each projection value u, obtaining B(u). A one-bit operation on S can suffice exactly when at most two labels together meet every B(u). Necessity follows from the two possible decoder outputs. For sufficiency, select a pair and send which of them works in each row. Ties can be resolved deterministically. With b transmitted bits the same proof gives a limit of 2^b labels. This is the ordinary hitting-set condition on projected answer lists, with an arbitrary lookup table allowed. The extension searches projections of size zero through three. An independent checker compares with exhaustive local truth tables up to complement. No formula or name for the winning local operation is required.

## Locked experiments

The sender has four bits. The search uses only the 16-entry return table. The problem generator and an independently coded evaluator obtain these tables from undirected connectivity with four switches, minimisation of three affine costs, returning a winning voter, and an unstructured control where one of three labels is excluded at each state. There are 32 unfiltered draws per family per batch. The replication seed was run after freezing the primary implementation. These are generated examples, with overlaps, from the same distributions.

| Observation language | Development, 128 | Replication, 128 |
|---|---:|---:|
| Raw coordinates, total bits | 317 | 327 |
| All nonzero linear forms over four bits, total bits | 272 | 282 |
| Raw plus all genuine two-input Boolean measurements up to complement, total bits | 210 | 222 |
| Basic grammar uses fewer bits than raw | 102 | 104 |
| Basic grammar wins / ties / loses versus all linear forms | 58 / 69 / 1 | 61 / 65 / 2 |
| Further improvement by composing with a third input | 45 | 48 |
| Forcing the first permitted label costs extra | 85 | 85 |
| Testing incompatible pairs alone yields an invalid code | 63 | 63 |

The 34 basic signals comprise four raw coordinates and five operations on each of six pairs. XOR, AND, OR and both directed differences exhaust genuinely binary Boolean operations up to output complement. The 262-signal grammar retains them and admits a second operation on a third bit, merging equal columns. The deeper experiment tested lengths up to two. Development choice03 exceeded that cap. Its basic three-signal solution gives an upper bound of three. All replication cases closed within two. In replication, exclude07 and exclude18 each needed only one three-bit parity but two basic signals. There is no uniform dominance over linear methods.

| Replication family | Fewer bits than raw | Fewer than all linear | More than all linear |
|---|---:|---:|---:|
| Connectivity | 26/32 | 26/32 | 0 |
| Minimum cost | 22/32 | 22/32 | 0 |
| Winning voter | 31/32 | 8/32 | 0 |
| Excluded label | 25/32 | 5/32 | 2 |

**Repeated inputs matter.** The two batches contained 95 and 103 distinct return tables. Only 80 distinct replication tables were absent from development. On those 80 the basic grammar beat raw observation on 62, beat all linear forms on 39 and lost to them on two. Deeper composition reduced the required length on 31. This sensitivity analysis treats identical return tables as duplicates, even if their source descriptions differ. It does not remove isomorphisms under relabelling.

**Exploratory follow-up.** An arbitrary one-bit lookup on at most three inputs sufficed for 109 development and 96 replication records, including seven constant cases in each. It added 24 and 21 cases respectively beyond what the deeper grammar could encode in one bit. Seven additional cases survived the 80-table restriction. The lookup language is more expressive. The comparison does not equalise implementation costs or provide an independent holdout for the extension.

## Strong baselines and a negative result

Direct enumeration and an independently structured explicit set-cover solver agreed with the basic optimum on all 256 draws. The direct checker also agreed across the four other languages through their caps. It tests original return labels for all states. The checks are independent code in the same project, without outside adjudication.

| One-pass method | Development optimal | Replication optimal |
|---|---:|---:|
| Shortest expression first | 8/128 | 9/128 |
| Shortest, required to split current conflict | 21/128 | 17/128 |
| Greedy maximum unresolved conflicts split | 122/128 | 124/128 |
| Greedy with required conflict | 121/128 | 122/128 |
| Uniform random whole signal | 741/8192 | 671/8192 |
| Uniform random splitting signal | 1024/8192 | 1043/8192 |

There were 64 random orders per task, not 8,192 independent problems. In replication the unrestricted and constrained random selectors returned valid codes 3,052 and 5,247 times. The deterministic one-pass methods always returned valid codes. All had at most four signals. No post-hoc repair was credited.

**A necessary condition can make greedy choice worse.** In development exclude11 the unrestricted greedy method chose x0 followed by (x1 AND NOT x2), an optimal pair. The selected conflict 1100, 1110, 1111 cannot be split by x0, so the controller disallowed that first step. An optimal order still exists because the second signal can be moved first. Constrained greedy chose x2 instead and used three signals. Exact branching preserves at least one optimal ordering. The chosen heuristic need not find it.

### Computation and limits

For the replication batch the basic recursive solver took 29.5 ms including grammar construction, versus 99.6 ms for direct enumeration and 139.9 ms for enumerating minimal conflicts and solving explicit cover. Constructing the output and checking it independently took another 14.9 and 34.7 ms. Raw-coordinate exact search took 13.7 ms and direct raw enumeration 11.8 ms. The deeper solver took 93.8 ms plus 31.6 ms for code and decoder construction and 436.1 ms for independent verification. The exploratory lookup took 9.7 ms plus 1.2 ms checking, compared with 253.6 ms for the scalar table oracle. Single Python 3.12 batch measurements, with implementation and order effects. Basic search used 914 memoised states and attempted 7,342 candidate refinements. Direct search tested 25,369 signal combinations. Those units are different.

Both primary batches took roughly 3.8 seconds each including data generation, controls, timing and record writing, excluding interpreter startup, the later extension and neural inference. Per-method selection times exclude generation, decoder construction and separate checking except where noted. The explicit cover path constructs all minimal conflicts. The greedy policy recomputes those as well, so no claim against an optimised general solver follows.

The 222 transmitted bits on replication used 349 operand occurrences, 332 distinct input positions summed across tasks and 127 two-input primitives. Raw projection used 327 input positions. Five chosen basic solutions needed more distinct inputs than the cheapest raw projection. **Transmission savings did not give aggregate raw-read savings.** The program charges a directed difference as one primitive. Lookup storage, sharing and internal logic are separate costs. The search is exponential in general. Merely expanding a table takes 2^n states. An exhaustive threshold check can test all combinations up to the target size. Linear-form generation itself grows exponentially. No general algorithmic speedup follows.

## What to learn from the local Qwen run

In both conditions Qwen constructs one signal at a time through three directly scored digit tokens. The syntax condition enforces legal expressions and no repeats. The obligation condition further masks digits that cannot complete a signal splitting a chosen conflict. It does not receive the selected solution, the optimum, the search tree or any task-specific human hints. Every emitted digit feeds the next model evaluation. The engine constructs and checks the decoder. This is a structured proposal experiment, with no free-text proof grades.

The locked schedule retains 16 unfiltered records and eight targeted records. The latter all happen to be networks because of generator order. Across 24 records there are 21 distinct tables. For every record direct enumeration verified that both successful and unsuccessful first choices remain available under the obligation mask, where success means some optimal completion exists. This differs from the V51 tie experiment. However, ordinary greedy already achieved 24/24 on this schedule. Qwen can match that accuracy at best. A separate optional stress test uses the four distinct development tables on which ordinary greedy missed. It is deliberately selected for that weakness. Keep the results separate.

No local model weights or original backend were available in the research workspace. The packaged runner passed fixed-input checks of both schedules, token feedback, resumption, rejection of damaged records and export. Windows launchers and live neural behaviour remain to be tested on the user's machine. This pilot cannot establish general idea discovery, transfer from raw prose or model-independent improvement. The human experiment remains separate.
