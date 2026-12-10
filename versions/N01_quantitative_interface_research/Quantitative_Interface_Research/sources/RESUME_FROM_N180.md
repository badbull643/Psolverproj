# START HERE — N180
Read RESEARCH_STRATEGY_GUIDE.md first (section 11: priorities and roadmap; olympiad and Qwen testing paused; focus guard). Then read continuation/N180_interfaces/N180_RESEARCH_NOTE.md. All 2480 N179 checksum entries verified on inheritance; the N179 front matter is in history/N179_at_N180. No new Qwen inference.

## N180 question
What must cross a shared vocabulary for joint consequences to be recovered?

## Answers
- **I1:** under product semantics, sending U's interface projection is exact, and when T ∪ U is inconsistent T's projection is an interpolant. A background coupling outside the interface breaks this.
- **I2:** an interface alphabet is sufficient iff it expresses every T-closed set. The canonical alphabet is the incompatibility statements N_x ("no completion of T with private value x"). The number of classes equals N147's residual count.
- **I3:** iterated exchange in a restricted alphabet is sound and terminates.
  - It is complete within two rounds if one side's projection is expressible.
  - Iteration can strictly beat one round.
  - A box alphabet can stall where an affine alphabet succeeds.
- **I4:** linear interface width is the Goursat coupling c(T).
- **Demo:** a real/integer exchange through N177. The real side sends 0 ≤ z ≤ 3/2, the integer side returns z = 1, and the real side certifies y² = 1. All certificates were verified, with exact controls.

Checks: tests.py, about 1,400 cases, 0 failures, 5.7 s. No novelty claim.

## Next: N181 (roadmap)
Quantified statements and functional equations: substitution/instantiation closure with a budget. Ask which interface statements are expressible at budget d. Keep it scoped. Positive-upper-slack conjecture open.
