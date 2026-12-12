# V51 · Repaired drafts as worked proofs

Post-grading demonstration. Each proof uses the exact candidate and equation choices supplied to the repaired condition. The arithmetic and wording were produced by a deterministic template. These are separate from Qwen’s answers and grades.

## P1

The minimum is **2**. Take **00010010** in order from x1 to x8. All equations use arithmetic modulo two.

| Row | Original equation | Substitution |
|---|---|---|
| E1 | x3 + x4 + x5 + x6 = 1 | 0 + 1 + 0 + 0 ≡ 1 |
| E2 | x1 + x2 + x4 + x8 = 1 | 0 + 0 + 1 + 0 ≡ 1 |
| E3 | x1 + x3 + x4 + x6 + x7 = 0 | 0 + 0 + 1 + 0 + 1 ≡ 0 |
| E4 | x2 + x6 + x8 = 0 | 0 + 0 + 0 ≡ 0 |
| E5 | x1 + x5 + x6 = 0 | 0 + 0 + 0 ≡ 0 |

The assignment satisfies every equation. Adding rows modulo two cancels variables that occur an even number of times.

- E1 gives x3 + x4 + x5 + x6 = 1.
- E1 + E3 + E4 + E5 gives x2 + x7 + x8 = 1.

Each odd sum requires a 1. The 2 variable sets are disjoint, so those ones must occupy different positions. The assignment has exactly 2 ones, attaining that bound.

## P2

The minimum is **1**. Take **00100000** in order from x1 to x8. All equations use arithmetic modulo two.

| Row | Original equation | Substitution |
|---|---|---|
| E1 | x1 + x4 + x5 + x7 + x8 = 0 | 0 + 0 + 0 + 0 + 0 ≡ 0 |
| E2 | x2 + x4 = 0 | 0 + 0 ≡ 0 |
| E3 | x4 + x7 = 0 | 0 + 0 ≡ 0 |
| E4 | x2 + x3 + x8 = 1 | 0 + 1 + 0 ≡ 1 |
| E5 | x2 + x4 + x5 + x8 = 0 | 0 + 0 + 0 + 0 ≡ 0 |

The assignment satisfies every equation. Adding rows modulo two cancels variables that occur an even number of times.

- E1 + E4 + E5 gives x1 + x3 + x7 + x8 = 1.

This odd sum rules out the all-zero vector. The given assignment has one 1, proving minimality.

## P3

The minimum is **2**. Take **10001000** in order from x1 to x8. All equations use arithmetic modulo two.

| Row | Original equation | Substitution |
|---|---|---|
| E1 | x1 + x3 + x6 + x8 = 1 | 1 + 0 + 0 + 0 ≡ 1 |
| E2 | x2 + x4 + x5 + x6 + x7 + x8 = 1 | 0 + 0 + 1 + 0 + 0 + 0 ≡ 1 |
| E3 | x1 + x2 + x3 + x5 + x6 + x7 + x8 = 0 | 1 + 0 + 0 + 1 + 0 + 0 + 0 ≡ 0 |
| E4 | x1 + x2 + x4 + x5 + x7 = 0 | 1 + 0 + 0 + 1 + 0 ≡ 0 |
| E5 | x2 + x4 + x5 + x6 + x8 = 1 | 0 + 0 + 1 + 0 + 0 ≡ 1 |

The assignment satisfies every equation. Adding rows modulo two cancels variables that occur an even number of times.

- E1 gives x1 + x3 + x6 + x8 = 1.
- E1 + E3 gives x2 + x5 + x7 = 1.

Each odd sum requires a 1. The 2 variable sets are disjoint, so those ones must occupy different positions. The assignment has exactly 2 ones, attaining that bound.

## P4

The minimum is **2**. Take **10000100** in order from x1 to x8. All equations use arithmetic modulo two.

| Row | Original equation | Substitution |
|---|---|---|
| E1 | x2 + x4 + x5 + x6 + x7 = 1 | 0 + 0 + 0 + 1 + 0 ≡ 1 |
| E2 | x1 + x4 + x6 + x7 = 0 | 1 + 0 + 1 + 0 ≡ 0 |
| E3 | x6 + x7 + x8 = 1 | 1 + 0 + 0 ≡ 1 |
| E4 | x4 + x8 = 0 | 0 + 0 ≡ 0 |
| E5 | x1 + x3 + x6 + x8 = 0 | 1 + 0 + 1 + 0 ≡ 0 |

The assignment satisfies every equation. Adding rows modulo two cancels variables that occur an even number of times.

- E1 gives x2 + x4 + x5 + x6 + x7 = 1.
- E2 + E3 + E4 gives x1 = 1.

Each odd sum requires a 1. The 2 variable sets are disjoint, so those ones must occupy different positions. The assignment has exactly 2 ones, attaining that bound.

## P5

The minimum is **3**. Take **10001100** in order from x1 to x8. All equations use arithmetic modulo two.

| Row | Original equation | Substitution |
|---|---|---|
| E1 | x1 + x6 + x7 + x8 = 0 | 1 + 1 + 0 + 0 ≡ 0 |
| E2 | x1 + x2 + x3 + x4 + x5 + x6 = 1 | 1 + 0 + 0 + 0 + 1 + 1 ≡ 1 |
| E3 | x1 + x2 + x4 + x6 + x7 = 0 | 1 + 0 + 0 + 1 + 0 ≡ 0 |
| E4 | x1 = 1 | 1 ≡ 1 |
| E5 | x1 + x4 + x5 + x8 = 0 | 1 + 0 + 1 + 0 ≡ 0 |

The assignment satisfies every equation. Adding rows modulo two cancels variables that occur an even number of times.

- E1 + E4 gives x6 + x7 + x8 = 1.
- E4 gives x1 = 1.
- E1 + E3 + E4 + E5 gives x2 + x5 = 1.

Each odd sum requires a 1. The 3 variable sets are disjoint, so those ones must occupy different positions. The assignment has exactly 3 ones, attaining that bound.

## P6

The minimum is **2**. Take **01001000** in order from x1 to x8. All equations use arithmetic modulo two.

| Row | Original equation | Substitution |
|---|---|---|
| E1 | x1 + x3 + x6 + x7 = 0 | 0 + 0 + 0 + 0 ≡ 0 |
| E2 | x1 + x2 + x5 + x6 + x7 = 0 | 0 + 1 + 1 + 0 + 0 ≡ 0 |
| E3 | x3 + x5 + x6 + x7 = 1 | 0 + 1 + 0 + 0 ≡ 1 |
| E4 | x1 + x2 + x8 = 1 | 0 + 1 + 0 ≡ 1 |
| E5 | x3 + x4 + x5 + x6 + x7 + x8 = 1 | 0 + 0 + 1 + 0 + 0 + 0 ≡ 1 |

The assignment satisfies every equation. Adding rows modulo two cancels variables that occur an even number of times.

- E1 + E3 gives x1 + x5 = 1.
- E1 + E4 gives x2 + x3 + x6 + x7 + x8 = 1.

Each odd sum requires a 1. The 2 variable sets are disjoint, so those ones must occupy different positions. The assignment has exactly 2 ones, attaining that bound.

## N1

The minimum is **2**. Take **00010010** in order from x1 to x8. All equations use arithmetic modulo two.

| Row | Original equation | Substitution |
|---|---|---|
| E1 | x6 = 0 | 0 ≡ 0 |
| E2 | x1 + x7 + x8 = 1 | 0 + 1 + 0 ≡ 1 |
| E3 | x1 + x3 + x4 + x5 + x6 + x8 = 1 | 0 + 0 + 1 + 0 + 0 + 0 ≡ 1 |
| E4 | x3 + x5 + x6 + x7 + x8 = 1 | 0 + 0 + 0 + 1 + 0 ≡ 1 |
| E5 | x1 + x3 + x8 = 0 | 0 + 0 + 0 ≡ 0 |

The assignment satisfies every equation. Adding rows modulo two cancels variables that occur an even number of times.

- E1 + E4 + E5 gives x1 + x5 + x7 = 1.
- E2 + E3 + E4 gives x4 + x8 = 1.

Each odd sum requires a 1. The 2 variable sets are disjoint, so those ones must occupy different positions. The assignment has exactly 2 ones, attaining that bound.

## N2

The minimum is **2**. Take **00001001** in order from x1 to x8. All equations use arithmetic modulo two.

| Row | Original equation | Substitution |
|---|---|---|
| E1 | x1 + x2 + x3 + x4 + x7 = 0 | 0 + 0 + 0 + 0 + 0 ≡ 0 |
| E2 | x1 + x3 + x4 + x5 + x7 + x8 = 0 | 0 + 0 + 0 + 1 + 0 + 1 ≡ 0 |
| E3 | x1 + x7 + x8 = 1 | 0 + 0 + 1 ≡ 1 |
| E4 | x1 + x2 + x3 + x4 + x8 = 1 | 0 + 0 + 0 + 0 + 1 ≡ 1 |
| E5 | x1 + x2 + x3 + x5 = 1 | 0 + 0 + 0 + 1 ≡ 1 |

The assignment satisfies every equation. Adding rows modulo two cancels variables that occur an even number of times.

- E1 + E5 gives x4 + x5 + x7 = 1.
- E2 + E3 + E4 + E5 gives x3 + x8 = 1.

Each odd sum requires a 1. The 2 variable sets are disjoint, so those ones must occupy different positions. The assignment has exactly 2 ones, attaining that bound.

## N3

The minimum is **2**. Take **00001010** in order from x1 to x8. All equations use arithmetic modulo two.

| Row | Original equation | Substitution |
|---|---|---|
| E1 | x1 + x2 + x5 + x8 = 1 | 0 + 0 + 1 + 0 ≡ 1 |
| E2 | x1 + x3 + x5 + x8 = 1 | 0 + 0 + 1 + 0 ≡ 1 |
| E3 | x2 + x4 + x5 + x6 = 1 | 0 + 0 + 1 + 0 ≡ 1 |
| E4 | x1 + x6 = 0 | 0 + 0 ≡ 0 |
| E5 | x2 + x3 + x4 + x5 + x7 = 0 | 0 + 0 + 0 + 1 + 1 ≡ 0 |

The assignment satisfies every equation. Adding rows modulo two cancels variables that occur an even number of times.

- E1 gives x1 + x2 + x5 + x8 = 1.
- E3 + E5 gives x3 + x6 + x7 = 1.

Each odd sum requires a 1. The 2 variable sets are disjoint, so those ones must occupy different positions. The assignment has exactly 2 ones, attaining that bound.

## N4

The minimum is **2**. Take **10000010** in order from x1 to x8. All equations use arithmetic modulo two.

| Row | Original equation | Substitution |
|---|---|---|
| E1 | x2 + x3 + x4 + x5 + x6 + x8 = 0 | 0 + 0 + 0 + 0 + 0 + 0 ≡ 0 |
| E2 | x1 + x2 + x3 + x4 + x6 + x8 = 1 | 1 + 0 + 0 + 0 + 0 + 0 ≡ 1 |
| E3 | x2 + x3 + x4 + x6 + x7 = 1 | 0 + 0 + 0 + 0 + 1 ≡ 1 |
| E4 | x1 + x2 + x8 = 1 | 1 + 0 + 0 ≡ 1 |
| E5 | x2 + x3 + x4 + x6 + x8 = 0 | 0 + 0 + 0 + 0 + 0 ≡ 0 |

The assignment satisfies every equation. Adding rows modulo two cancels variables that occur an even number of times.

- E1 + E3 gives x5 + x7 + x8 = 1.
- E4 + E5 gives x1 + x3 + x4 + x6 = 1.

Each odd sum requires a 1. The 2 variable sets are disjoint, so those ones must occupy different positions. The assignment has exactly 2 ones, attaining that bound.

## N5

The minimum is **2**. Take **11000000** in order from x1 to x8. All equations use arithmetic modulo two.

| Row | Original equation | Substitution |
|---|---|---|
| E1 | x1 + x3 + x8 = 1 | 1 + 0 + 0 ≡ 1 |
| E2 | x1 + x4 + x5 + x7 + x8 = 1 | 1 + 0 + 0 + 0 + 0 ≡ 1 |
| E3 | x1 + x6 = 1 | 1 + 0 ≡ 1 |
| E4 | x2 + x5 + x7 = 1 | 1 + 0 + 0 ≡ 1 |
| E5 | x1 + x4 + x7 + x8 = 1 | 1 + 0 + 0 + 0 ≡ 1 |

The assignment satisfies every equation. Adding rows modulo two cancels variables that occur an even number of times.

- E1 gives x1 + x3 + x8 = 1.
- E2 + E4 + E5 gives x2 + x7 = 1.

Each odd sum requires a 1. The 2 variable sets are disjoint, so those ones must occupy different positions. The assignment has exactly 2 ones, attaining that bound.

## N6

The minimum is **2**. Take **00100010** in order from x1 to x8. All equations use arithmetic modulo two.

| Row | Original equation | Substitution |
|---|---|---|
| E1 | x1 + x3 + x4 = 1 | 0 + 1 + 0 ≡ 1 |
| E2 | x1 + x3 + x7 + x8 = 0 | 0 + 1 + 1 + 0 ≡ 0 |
| E3 | x3 + x4 + x5 + x7 = 0 | 1 + 0 + 0 + 1 ≡ 0 |
| E4 | x4 + x5 + x6 + x7 + x8 = 1 | 0 + 0 + 0 + 1 + 0 ≡ 1 |
| E5 | x1 + x2 + x3 + x7 + x8 = 0 | 0 + 0 + 1 + 1 + 0 ≡ 0 |

The assignment satisfies every equation. Adding rows modulo two cancels variables that occur an even number of times.

- E1 + E3 gives x1 + x5 + x7 = 1.
- E3 + E4 gives x3 + x6 + x8 = 1.

Each odd sum requires a 1. The 2 variable sets are disjoint, so those ones must occupy different positions. The assignment has exactly 2 ones, attaining that bound.
