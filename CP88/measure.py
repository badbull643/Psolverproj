"""Post hoc diagnostic. The two examples were selected on the original panel."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from psolver import Workspace, json
from editor_test import conservative
from editor_lab import requests
from grow import load_c1
from collections import Counter

w = Workspace()
row = json.loads(Path(__file__).with_name('demo.json').read_text())[0]
tables = list(conservative(4))
mask = requests(load_c1(w.a), tables)[0]
labels = [(mask >> i) & 1 for i in range(len(tables))]
assert [tables[7], tables[1]] == [tuple(map(tuple, t)) for t in row['tables']]
assert [labels[7], labels[1]] == row['labels']
w.enqueue(row)
while w.queue:
    event = w.step()
    print(event['kind'], event['status'], event['metrics'])
counts = Counter((labels[i], pred) for i, pred in enumerate(w.predict(1, tables)) if i not in (1, 7))
print('remaining (label, prediction)', sorted(counts.items()))
print('correct', sum(n for (x,y),n in counts.items() if x == y),
      'constant 1', sum(n for (x,y),n in counts.items() if x == 1))
for session in (Workspace(), w):
    session.enqueue(dict(kind='panel', tables=tables, labels=labels, questions=3, slices=2))
    while session.queue:
        e = session.step()
        print(e['kind'], e['status'], e['metrics'])
