import json,csv,zipfile,hashlib,io
from math49 import *
from pathlib import Path
assert sha(Path('grades.csv').read_bytes())=='5097e7142aa330dab32d6ffc40665c59136a87ff257d2eeaa9896d138f14562c'
p=json.load(open('LOCK.json'))
assert p['schedule']==schedule() and list(tasks())==p['tasks']
with zipfile.ZipFile('Shape_Qwen_V49_Windows_V7Path.zip') as kit:
 for f in ['math49.py','LOCK.json']:assert kit.read(f)==Path(f).read_bytes()
g={x['id']:x for x in csv.DictReader(open('grades.csv'))}
r=list(csv.DictReader(open('paired.csv')))
z=zipfile.ZipFile('BLIND.zip')
assert len(r)==len(g)==18 and set(g)==set(x['id'] for x in r)==set(x['id'] for x in csv.DictReader(io.StringIO(z.read('grades.csv').decode())))
T={t['id']:t for t in tasks()}
arms=['minimal','conventional','structural']
for x,y in zip(r,schedule()):
 assert x['arm']==y['arm'] and x['task']==y['task']
 assert g[x['id']]['complete']==x['complete'] and x['status']=='ok'
 assert (x['finish']=='length')==(int(x['output_tokens'])==1280)
 q,a=z.read(x['id']+'.txt').decode().split('\n\nRESPONSE\n')
 assert q==statement(T[x['task']]) and a.strip()
S={(x['task'],x['arm']):int(x['complete']) for x in r}
stats={}
for arm in arms+['total']:
 R=[x for x in r if arm=='total' or x['arm']==arm]
 stats[arm]=sum(int(x['complete']) for x in R)
 print(arm,stats[arm],sum(x['finish']=='length' for x in R),*[sum(int(x[k]) for x in R) for k in ['input_tokens','output_tokens','model_ns','setup_ns','build_ns','tokenize_ns']])
del stats['total']
for a,b in [arms[1:],arms[1:][::-1]]:stats[a+'_only']=sum(S[i,a]>S[i,b] for i in T)
assert stats==json.load(open('summary.json'))
def pack(rows):
 odds=[set(positions(m)) for m,b,*_ in rows if b]
 return max(len(q) for k in range(len(odds)+1) for q in combinations(odds,k) if sum(map(len,q))==len(set().union(*q)))
for i,t in T.items():
 raw=[(m,(t['b']>>j)&1) for j,m in enumerate(t['A'])]
 sol=[x for x in range(256) if all((x&m).bit_count()%2==b for m,b in raw)]
 assert len(sol)==8
 C,F=[support(t,a) for a in arms[1:]]
 print(i,min(x.bit_count() for x in sol),*[pack(q) for q in (raw,C,F,raw+C,raw+F)])
