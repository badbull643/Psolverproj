You will translate a mathematics problem into a short Python encoding that a solver program reads.
Translate literally. Do not solve the problem.

The encoding defines:
  PARAMS = {...}          every number that appears in the problem statement, with a name
  KIND = "..."            one of: "count", "max", "min", "exists", "all", "sum", "value"
  def OBJECTS(**PARAMS)   the objects the problem is about, built ONLY from the constructors below
  def ok(x, **PARAMS)     True when object x satisfies the condition in the statement, written as stated
  def score(x, **PARAMS)  only for "max"/"min": the quantity to maximise or minimise
  def value(**PARAMS)     only for KIND "value": a direct computation of what the problem asks, written literally

KIND meanings:
  count   how many objects satisfy ok
  max/min the largest/smallest score among objects satisfying ok (for "smallest positive integer n such that...",
          use OBJECTS = integers(1, None), KIND "min", and no score)
  exists  whether some object satisfies ok (answer yes/no)
  all     the list of all objects satisfying ok
  sum     the sum of all objects satisfying ok
  value   the answer is a direct computation (use only when the problem describes a process to carry out)

Constructors (the only way to describe objects):
  integers(lo, hi)        integers from lo to hi; use None for no bound (integers(1, None) = positive integers)
  subsets(ground, size)   subsets (as Python frozensets) of a finite list; size is optional
  sequences(symbols, n)   tuples of length n over the given symbols
  tuples(A, B, ...)       tuples whose coordinates come from lists or from integers(...)
  permutations(items)     orderings of items, as tuples
  functions(domain, codomain), colourings(items, colours)   assignments; read with x[item]
  cells(rows, cols)       the cells (row, column) of a grid, numbered from 1; points(rows, cols) is the same
  math and itertools are available.

Rules:
  - Every number in the statement goes in PARAMS, and the code uses the names, not the numbers.
  - Objects take the most literal form the statement uses (a colouring stays a colouring).
  - ok() states the condition exactly as the problem does. Do not add facts you derived, bounds, shortcuts,
    symmetry assumptions or the answer. Do not make the search faster.
  - If the problem cannot be written this way (for example it is about real numbers or is a geometry proof), write
    only: OUTSIDE = "reason"
  - Reply with the encoding only, in one ```python block.
