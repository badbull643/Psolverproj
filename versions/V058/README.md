# V58 · Reproduction

Start with [V58_RESEARCH_REPORT.md](V58_RESEARCH_REPORT.md) and the unchanged [RESEARCH_STRATEGY_GUIDE.md](RESEARCH_STRATEGY_GUIDE.md). Open V58_Contradiction_Lab.html locally with JavaScript enabled. Choose the set or binary arithmetic example and try either reply. Every path finishes with three recorded observations that refute the original rule. This is a proof game after inconsistency has already been established.

The **checkpoint** contains the working code. Extract it and run the following from the folder containing replay.py using CPython 3.12.16 with assertions enabled. No packages or network are needed.

    python replay.py

Windows installations with the launcher can use py -3.12 replay.py. Allow roughly a minute depending on CPU. Checksums are verified before a fresh build in a temporary directory. The script compares all 50 deterministic generated files, including raw decision trees and the lab. Original *_ns.json files are measurements in elapsed nanoseconds excluded from byte comparisons. Platform line endings and Python versions can affect comparisons. To check the interactive logic with a recent Node.js runtime run the following.

    node test_lab.js

This tests the paths with a minimal document stub. To verify the existing raw data alone run python validate.py in a working copy, since running individual scripts directly can replace measurements.

## Reading the files

- PLAN.md, MINER.sha256, LAWS.sha256 and FREEZE.sha256 record stages of the main experiment. EXTENSION.md separates later exploration. SHA256SUMS.txt covers all top-level files other than itself.
- RESEARCH_STRATEGY_GUIDE.md, core.py, sets_law.json and linear_law.json are inherited unchanged from V57. The two singular law files are the old hand-designed strategies. The plural *_laws.json files contain the new discoveries.
- mine.py constructs the primitive rows and closes every small projection. Truth table bit 2a+b encodes the gate output on (a,b). Each law file contains three lists for base, base with extension one, base with extension two. A pair [mask, value] forbids f AND mask equal to value for a truth table f. Bit j means input index j. The three census fields are tuples tested, forbidden patterns before minimisation, and minimal forbidden patterns. The blind check lists closed relations and containment checks. The timer pairs in mine_ns.json give generation and blind cross-check.
- experiment.py constructs the catalogues and trees. Each domain JSON records D, the input masks in index order, F, the truth tables, group codes 0 to 3, expressions and class weights. A set expression is a list of [required, forbidden] pairs combined by OR. Arithmetic [a,c,b] has linear bit mask a, constant c, and product mask b for pairs with input masks 3,5,6,9,10,12. A node in each tree is [input index, yes, no], starting at zero. Negative pointer −1−i names function i. Null means an impossible answer within the catalogue. A complete replay is obtained by starting at the root and reading the selected bits of F[i]. Domain timers report population and tree build times per strategy.
- score.py gives results.csv, score.log and stress.json. Budget 0 means final recovery. spent and weight are mean questions and total displayed point counts. max is the maximum labels, exact means unique survivor, small is a base refutation using up to three answers, any is any-size rejection, diagnosis is evidence of every needed operation by short witnesses and diagnosis4 includes arithmetic width four. known means all survivors agree on group. error is provisional first-survivor error over the pool of unasked example-target pairs. The log averages the omitted groups equally. Stress fields give counts of empty catalogues, wrong leaves, outside tasks and cumulative label counts.
- validate.py separately checks direct projections, semantic characterisations and tree walks. lift.py and ternary.py search induced input operations. In lift.json the last character of a key is the language code. Tables return input indices. ternary.json gives three-bit table numbers and row maps in lexicographic order.
- compress.py searches for opposite predictions after splitting minimal contradictions. compress.json supplies the two domains at seven sizes. Inputs are anonymised by a permutation mapping indices to input masks. Each node gives an ask index and yes and no branches, or a witness. wheel.py performs independent minimax recursion on the restricted cycle examples.
- lab.py builds the offline lab from compress.json and template.html. test_lab.js exercises all 70 terminal paths. The separate continuation archive includes the complete checkpoint and the original V57 continuation intact.
