from expose import *
from itertools import permutations
t=perf_counter();tables=json.load(open('tables.json'));Z={};data={}
opt={(s,sum(w)):R[0][0] for s,w,b,R,*_ in map(json.loads,open('results.jsonl'))}
for s,T in tables.items():
 F=bytes(T);A,_=candidates(F,'cover')
 if not A:continue
 data[s]=[]
 for w in [(1,)*7,(1,2,3,4,1,2,3)]:
    q=choose(A,w);b=q[0];d=opt[s,sum(w)]
    H=Z.setdefault((s[:3],sum(w)),Counter());H['n']+=1
    H['belowFull']+=d<sum(w[i] for i in prune(F,tuple(range(7)))[1])
    options=[]
    for G,X,Y,g in sorted(A):
        if sum(w[i] for i in X)!=b:continue
        for P in permutations(zip(X,Y)):
            I,J=zip(*P);p=(b,G,I,J,g)
            a,c=policy(F,w,p);options.append([c,a,G,I,J,list(g)])
    H['trials']+=len(options)
    H['possible']+=min(options)[0]==d
    H['always']+=max(options)[0]==d
    H['anyfirst']+=min(o[1] for o in options)==d
    data[s].append([d,len(options),min(options),max(options)])
for k,h in Z.items():print(k,h)
json.dump(data,open('ties.json','w'));print(perf_counter()-t,resource.getrusage(0).ru_maxrss)
