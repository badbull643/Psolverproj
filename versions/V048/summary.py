import json,statistics as st
from collections import Counter
A=json.load(open('times.json'));T=list(map(json.loads,open('tasks.jsonl')))
P=list(map(json.loads,open('proofs.jsonl')))
D={x[0]:x[3] for x in A if x[1]=='dp' and not x[2]}
assert len(P)==800 and len(D)==160
B={(t['task']['id'],t['mode']):t for t in P}
for i,m,r,c,ok,z,*_ in A:
 a=B[T[i]['id'],m];assert T[i]==a['task'] and a['plan']['cost']==c and a['ok']==ok
 assert c>=D[i] and (not ok or c==D[i]) and (ok or m.startswith('greedy'))
for m in ['lazy','degree','greedy-lazy','greedy-degree','dp']:
 q=[x for x in A if x[1]==m];p=[x for x in q if not x[2]]
 print(m,'proved,initial optimal,states,obligations,plans,degrees,proof nodes',*[sum(x[j] for x in p) for j in [4]],sum(x[5]==D[x[0]] for x in p),*[sum(x[j] for x in p) for j in range(6,11)])
 print('ms median batch and phases',*[round(st.median(sum(sum(x[j:k]) for x in q if x[2]==r) for r in range(5)),3) for j,k in [(12,16),(12,13),(13,14),(14,15),(15,16)]])
 print('verify ms',round(1000*sum(float(l.split()[-1]) for l in open('verify.log') if l.split()[1]==m),2))
 if m=='lazy':
  print('all possible',sum(3**len(t['w']) for t in T),'improved',Counter(x[5]-x[3] for x in p))
  for i in range(0,160,40):
   Q=p[i:i+40]
   print(T[i]['id'],sum(x[5]==x[3] for x in Q),*[sum(B[T[x[0]]['id'],mode]['ok'] for x in Q) for mode in ['greedy-lazy','greedy-degree']],sum(x[6] for x in Q),sum(B[T[x[0]]['id'],'dp']['count']['states'] for x in Q))
  print('largest',max((x[5]-x[3],x[0]) for x in p))
for m in ['raw','dyn']:
 q=[x.split() for x in open('old.log') if x.split()[1]==m];assert len(q)==160
 assert all(int(x[2])==D[i] and x[0]==T[i]['id'] for i,x in enumerate(q))
 print(m,sum(int(x[3]) for x in q),sum(int(x[4]) for x in q),sum(float(x[-1]) for x in q))
