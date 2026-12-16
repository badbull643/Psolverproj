# Exposed development, not primary
Initial implementation: new_design 01 checked at 2277, 10 ordered pair
at 4654 (conditional), 12 absolute difference at 5488 (conditional),
04 median unresolved at 30k, 08 pair sum/difference at 14660.
All returned successful certs independently replayed. Generic
memoization of cover scan, bounded tree trial and shared vector
subexpression reuse applied **before** freeze; withheld conditionals
in basis enumeration (branch composition is isolated; inherited
fallback retains full grammar). After this, smoke all 12 old designs:
11/12 correct, median still unresolved; 10 at 4517, 12 at 4338
(no optional inherited library flags in smoke). No target-specific fix.
Cut regression 04 and 12 had successful checked conditional
composition, 01 direct construction, 21/24 certified obstructions.
Cut fresh old 04/12 unresolved, 01 checked, 21/24 obstruction.
156 tests pass. Training formal after source commit, no retune.
