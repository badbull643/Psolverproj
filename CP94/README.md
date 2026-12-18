# CP94 | Can PSolver improve the way it searches for improvements?

PSolver constructed a new generator for edits to CP93 stopping programs. It kept CP93's existing parent selection rule. The generator improved short searches with the original operand order, but the improvement disappeared when we shuffled that order. The full-budget programs cost slightly more per solution on the larger tasks. CP94 is opt-in.

## What the solver could change

A B method has five executable expressions. One assigns a priority to each potential parent, with smaller values selected first. Four choose a subtree to replace, a constructor and two operands. They can inspect CP93's score in thousandths, program size, current round, birth round, the score of the parent that produced the program, how many edits were tried, the latest and cumulative child scores and duplicate count. The generator also sees four random integers. Records update after a proposal, with a snapshot taken for each round. The procedure only sees information already available during synthesis.

I supplied these inputs, CP90 arithmetic and graft semantics, the stopping-program language, CP93 cost model, objective and budgets. I kept the cheapest program for each identical stopping pattern and returned the cheapest overall. The editable selector decides which programs to expand. CP94 does not change the verifier, its own outer selection objective or the Python interpreter.

[discovery.py](discovery.py) tries generic CP90 graft edits to the five expressions. It keeps up to four methods with distinct vectors of search scores. A method's score is the average best cost over six rounds relative to the initial cost, averaged over four CP93 training subsets and two random streams per subset. The joint search evaluated 165 distinct methods. A follow-up froze the winning generator and evaluated 69 methods including the incumbent with only the selector open to edits. None improved on the incumbent.

## What it found

The learned B expressions are in [results.json](results.json). In simplified form the method:

- Keeps selecting parents in order of increasing cost.
- Uses the same random integer for both the edit location and the constructor, reduced modulo the relevant list lengths.
- Chooses the left operand using the producing parent's score times the round number, modulo the operand list length.
- Caps a random integer at the number of nodes in the program to choose the right operand.

The last choice almost always lands on the first item immediately after the subtrees in the operand list. That item is normally the calibration step number, called index. A follow-up randomized only the order of the operand leaves, preserving the initial archive, available operations and paired random streams.

## Short searches

Each method starts with the same 3,220 atoms and binary expressions. Each gets 144 further proposals, four parents times six edits over six rounds. Duplicate proposals consume slots. There are 24 paired searches with new combinations of training paths, batch sizes and random streams. The scores here are the costs of the stopping programs on the synthesis tasks, not deployment measurements.

| Method | Mean final cost | Wins / ties / losses vs fixed |
|---|---:|---:|
| Fixed CP93 procedure | 1,814.97 | — |
| Learned | 1,735.68 | 11 / 12 / 1 |
| Learned with history fields zeroed | 1,725.61 | 12 / 12 / 0 |

The generator-only arm matches the learned arm exactly. The selector-only arm matches the fixed arm. Removing history leaves size, price, round and random draws available. [order.py](order.py) repeated each comparison with four permutations. Across those 96 comparisons, learned cost averaged 1,822.64 against 1,822.17 for fixed, with 4 wins, 78 ties and 14 losses. See [order.json](order.json). The result is consistent with exploiting the position of a useful operand. It does not establish a general improvement from using history.

## Full CP93 budget

[full.py](full.py) runs six paired seeds with 12 parents and 64 proposals per parent for six rounds, giving 4,608 proposal slots beyond the identical initial archive. Seed 93001 reproduces all six CP93 best scores and the original winner exactly. The vectorized scorer is checked against the scalar evaluator for every finalist.

All finalists are frozen before running 24 new search schedules on the same 36 archived order-6/7 jobs. Costs use CP93's logical accounting including calibration, observation, ranking and stopping work. They average across projected batch sizes 5, 17, 49, 85, 175, 500 and 811. The costs exclude the work of discovering the method and synthesizing the policy. No wall-clock gain is claimed.

| Method | Synthesis cost | Deployment cost per solution | Coverage |
|---|---:|---:|---:|
| Fixed | 1,802.78 | 5,256.90 | 88.31% |
| Learned | 1,801.48 | 5,265.29 | 87.92% |
| Learned with history fields zeroed | 1,789.25 | 5,121.26 | 88.39% |

The history-free intervention was a diagnostic, not a separately learned method. Its apparent advantage needs an independent check given the operand order sensitivity. [Full results](full.json) include the selected stopping programs, search curves and deployment breakdowns.

## Run from the repository root

Use CPython 3.12. Only the full-budget script requires NumPy. Omit --verify to regenerate the corresponding file. The demo uses the saved method to synthesize a stopping program for a supplied batch-size profile. Add --trace to print each parent, child, score and duplicate flag.

    python3 CP94/discovery.py --verify
    python3 CP94/order.py --verify
    python3 CP94/full.py --verify
    python3 CP94/demo.py --jobs 11 45 125 330 880 --seed 94500
