# CP35-E initial paired validation (partial session)

Both modes successfully certified the distinct literal claim
`exists(x, integers(0,100), 9*x==207)` with the witness `207/9` (23).
Separate per-certificate replay of both succeeded. No change to frozen
configuration or strict source.

| Branch | Mode | Outcome | Total branch paid |
|---:|---|---|---:|
| 4 | cold | certified | 1,296,925 |
| 5 | candidate | certified | 1,833,355 |

Candidate paid work +41.4% vs cold on this task; equal proof coverage.
The candidate started from the training catalogue rather than an inherited
solved-task memo. The proof programs and grammar do not yet establish
a general input-to-witness mathematical method. The other validation and
transfer cases are not included in this snapshot. Do not infer the final
selection or complete-session replay from this prefix.

See first-validation-prefix.json for the empty-start/inherited counts,
checked proof wires, costs, and append-only log prefix commitment.
See NEXT_DEVELOPMENT.md for the concrete architectural gap traced from
these results. This is disclosed exploratory evidence, not formal
independent discovery or permission to restore the mathematical library.
