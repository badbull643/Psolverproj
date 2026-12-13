# Shape of a Problem · law-discovery engine (V102), complete code

This is the complete engine as of V102, 13 December 2026. The modules build on each other, and all of them are needed:

| Module | What it adds |
|---|---|
| `laws_v96.py` | the grammar (factors pow, onep, exp, sin, cos; one- and two-factor templates), dimensional analysis, fitting, the 12 V96 laws |
| `laws_v96b.py` | loading Feynman laws from PMLB metadata (units, ranges) |
| `laws_v98.py` | certificates (irrelevant group, non-separable, sign, monotone), the measurement oracle on dimensionless groups, the level-1 engine |
| `laws_v99.py` | operations generated from a non-separability certificate (composition) |
| `laws_v100.py` | the lost-information certificate, the Thomsen (quasi-sum) certificate, the first bridges |
| `laws_v101.py` | the worklist solver: nodes, generated transformations (Transform, Compare, Combine, Separate, Abstract, Collect, Repeat), numeric bridges from the witness, naming, rival explanations, library, model trees and their evaluation |
| `laws_v102.py` | the sign-preserving factor, branch-connected inversion, generated names, query budget; **the entry point** |

## Requirements

- Python 3.10 or later, with `numpy`, `scipy` (1.8 or later, for `BSpline.design_matrix`) and `sympy`.
- Tested on Linux. Paths are built with forward slashes, which should also work on macOS and Windows; this has not been tested.

## Run

From the `engine/` folder:

    python laws_v102.py v102 fresh OUTDIR 1      # the 19-law fresh test, engine seed 1
    python laws_v102.py v101ref fresh OUTDIR 1   # V101 on the same laws
    python laws_v102.py v102 dev OUTDIR 1        # the development laws

From this folder, `python example.py` runs the engine on one law defined in code (velocity addition).

Each law takes up to about 150 s. Each run writes one JSON line per law to `OUTDIR`, with:
- the status;
- the full model tree;
- a readable form of the model;
- the certificates and the solver log;
- fit and query counts;
- the extrapolation error.

## Data

`data/pmlb_feynman/` holds the PMLB metadata files (formula, units and ranges) of the 119 Feynman laws. The data rows themselves are not needed: the engine samples each law from its formula.

`selection.json` and `operation_laws.json` are the outputs of V96b and V98 that later modules read.

## Notes

- **The function `f` is the measurement oracle.** The engine calls it only inside the training ranges. Extra measurements are counted as queries.
- **Results depend on a 150 s wall-clock cap per law,** so they can vary a little with machine speed.
- **The research record is in the save points.** That includes reports, frozen hashes, replays and the not-implemented lists. This folder is the code only.
