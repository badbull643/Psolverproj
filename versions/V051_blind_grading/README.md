# V51 · Blind proof grading checkpoint

12 December 2026 · One internal review before receiving any method mapping

The 51 anonymous responses span 12 systems. Two met the supplied binary rubric. This is a count of distinct responses, with shared prompts graded once. It cannot be used to rank methods or to estimate a per-problem success rate before the paired analysis. The reviewer had previous context about the study design. Method labels were withheld and content may give clues. No external adjudication took place.

## What counted

I required the answer to establish a minimum, supply an attaining assignment and give a valid reason excluding every smaller weight. I credited a cut-off response if it had completed that argument before the cutoff. A list of equations from which a reader could construct a lower bound did not count as a proof unless the answer actually made the argument. Testing a single bit position needs a reason that the other positions cannot work. I did not infer that reason from the question for the model.

- 3df05… verified 01001000 and used two disjoint groups that each require a one.
- 6c1b2… gave 00100000 and a valid split on x4. It had already established the minimum of one before the last sentence stopped.
- 05ffa… and 8528d… contained useful disjoint constraints and optimal vectors. The answers stopped without connecting those facts to a global minimum. They were scored zero.
- 019ba… and cf7fd… each chose the one possible common position of the odd equations, but gave no justification for reducing the singleton check to that position. They were scored zero.

A separate descriptive check found explicit optimal vectors in at least 18 responses, including some with false additional claims. This counts any such occurrence, even a candidate copied from supplied notes. It does not establish discovery, an endorsed final answer or a complete proof. This diagnostic was added after reading the answers and does not affect grades. The actual stop reasons and costs require the paired archive.

## Use

Place the exact grades.csv next to 05_ANALYSE_GRADES.cmd in the existing V51 run directory. Run 05 once and retain the local records. The next file for analysis is private_proof_v51/PROOF_RESULTS_V51.zip. Preserve this grade file and avoid changing grades after revealing methods.

## Reproduction

Run python freeze.py in this directory with assertions enabled. The script checks the original blind archive, independently enumerates all 256 assignments in two ways and reproduces the grades.csv from recorded judgments. It validates the arithmetic, IDs and file integrity. The prose judgments themselves remain review decisions. The CSV arithmetic.csv contains the correct optimum and all optimal assignments for each original question, plus detected examples from the answers. Treat assignments as strings to retain leading zeros. The source rubric and unchanged answer texts are inside BLIND_V51.zip. The full previous continuation remains separate.
