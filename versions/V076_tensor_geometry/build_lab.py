import csv,json
from pathlib import Path
def read(n):
    with open(n+'.csv') as f:return list(csv.DictReader(f))
d=json.loads(Path('tables.json').read_text())
p=read('predictions')
for k,v in d.items():
    v['rows']=[r for r in p if r['case']==k and not r['forced']]
    assert [[int(r['x']),int(r['y'])] for r in v['rows']]==v['points']
Path('Question_Lab.html').write_text(Path('lab.template').read_text().replace('DATA_HERE',json.dumps(d,separators=(',',':'))))
