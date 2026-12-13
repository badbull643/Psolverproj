# Shape of a Problem · V83: one engine running both halves, and a literature check before any open-case claim

13 December 2026 · Exploratory (one run per case, not frozen)

## 1 · One engine, both halves

`code/v83_engine.py` is the V81 engine (fixed slots, per-move seeds), with the orbit stage replaced by a **lattice-aware** one:

- The subgroup languages are ordered by containment.
- The finest open language is searched first.
- When a search *completes* without beating the incumbent, that is a certificate that the language cannot help. By containment, no language inside it can help either, so those are skipped without search.
- Raising the target keeps every earlier certificate valid.

Same budget (20 s per run), six instances, V81 orbit stage against the lattice-aware stage:

| Instance | V81 engine | **Joined engine** | Languages searched of total | Certified useless by a search | Skipped by implication |
|---|---|---|---|---|---|
| Rectangle-free 10 | 28 | **32** | 7 of 9 | 3 | 2 |
| Rectangle-free 13 | 45 | **48** | 8 of 9 | 1 | 1 |
| No-three-in-line 12 | 24 | 24 | 8 of 9 | 2 | 1 |
| Grid Sidon 9 | 13 | 13 | 5 of 9 | 3 | **4** |
| Corner-free 9 | 43 | 43 | 1 of 1 | 0 | 0 |
| Corner-free 12 | 63 | 63 | 1 of 1 | 0 | 0 |

- **Never worse, better on both rectangle cases** (48 against the known 52 at n = 13; V80 reached 45).
- Certificates let it skip up to 4 of 9 languages.
- **Caveat:** the gains may come partly from the new search order and time split (finest first, equal shares of the remaining time), not only from the skipped languages. One run each, so treat this as a lead.

## 2 · Literature check before any claim about open cases

Several V79a–V80 values beat our own reference runs. Before pointing the engine at "open" cases, I checked what is known:

| Problem | Our best | What the literature says | Verdict |
|---|---|---|---|
| Multiplicative Sidon sets in 1..N | 28 at N = 60; 42 at N = 100 | OEIS A338006 gives exact values to N = 83, including **a(60) = 30** and a(83) = 38 | **Our engine was 2 below optimal at N = 60.** N = 100 is beyond the table, but our 42 is very likely below the truth. Not a candidate |
| x + y = 3z in 1..N | 75 at N = 150 (the odd numbers) | The odd numbers give N/2; our exact run at N = 60 also gave 30 | Almost certainly the known easy optimum. Not a candidate |
| Corner-free sets (d > 0) in the n × n grid | 43 (n = 9), 63 (n = 12) | The literature studies asymptotics (Ajtai–Szemerédi, Green, Linial–Shraibman). Most papers use the stricter d ≠ 0 definition. **No table of small exact values was found** in a quick search | **Possibly untabulated, not "open".** A claim would need exact small values (provable by exhaustive search for n up to about 8) and a careful literature search, ideally with Daniel |

**Honest conclusion:** none of our numbers is a new result. The most promising direction for a first genuine contribution is to **tabulate exact small values** for a variant where no table appears to exist, such as corner-free sets with d > 0. Exhaustive search proves exact values; the engine supplies good lower bounds at larger n. That is modest but real, and checkable. It should start with a proper literature search, not a quick one.
