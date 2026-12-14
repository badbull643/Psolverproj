"""Write docs/VERSIONS.md from titles.json: every save point with its date, title, tag and folder."""
import json, re, sys
titles = json.load(open('titles.json'))
ERAS = [  # (first label, heading), following the version map in docs/NEW_CHAT_HANDOVER.md
    ('N01_quantitative_interface_research', 'Before V2 · quantitative interfaces and vocabulary growth (the N-series, up to N223)'),
    ('V002', 'V2–V7 · feedback loops and decoding pilots with a local model'),
    ('V008', 'V8–V25 · interfaces, obstruction certificates, obligations, bridge laws'),
    ('V026', 'V26–V48 · failed proofs specify objects; questions, forgetting, stopping, checkable plans'),
    ('V049', 'V49–V52 · Qwen pilots (paused after V52)'),
    ('V053', 'V53–V63 · elementary operations, the witness-driven engine, transfer'),
    ('V064', 'V64–V76 · the escalation engine, the stop rule, the interval theorem'),
    ('V077', 'V77–V89 · move registry, blind tests, implications, corner-free values, symmetry'),
    ('V090', 'V90–V95 · the unified engine: every operation available, witnesses choose'),
    ('V096', 'V96–V103 · law discovery'),
    ('V103_handover', 'Hand-over for a new chat'),
]
heads = dict(ERAS)
out = ['# Save points\n',
       'Every save point is one commit, tagged with the label below and dated with its own file times. ',
       'Its files are in `versions/<label>/`. Use `git show <label>` for what it added, or `git checkout <label>` for the project as it stood then.\n']
for lbl, when, t in titles:
    if lbl in heads: out.append(f'\n## {heads[lbl]}\n\n| Tag | Date (UTC) | Title |\n|---|---|---|')
    out.append(f'| [`{lbl}`](../versions/{lbl}/) | {when[:10]} {when[11:16]} | {t.replace("|", "·")} |')
open(sys.argv[1], 'w').write('\n'.join(out) + '\n'); print(len(titles), 'rows')
