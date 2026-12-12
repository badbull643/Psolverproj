import small, json,time,resource
from pathlib import Path
# Same decision engine and root order. Enforce the affordable-row bound once per node.
source=Path('small.py').read_text().split("if __name__")[0]
source=source.replace('        D=[lengths(A) for A in U]','''        if arm=='radius':
            space=[0]
            for v in T:space += [z^(v>>1) for z in space]
            U=[[x for x in A if min(((x>>1)^v).bit_count() for v in space)<=B] for A in U]
        D=[lengths(A) for A in U]''').replace('L[1]>2*limit','L.get(1,999)>2*limit').replace("B,'bound',False","B,method,False")
api={};exec(source,api)
start=time.perf_counter()
S=json.load(open('small.json'));data=list(map(json.loads,open('decisions.jsonl')))
out=[]
for i,r in enumerate(data):
    n,G=S[r['name']];R={}
    for k in range(3):
        arm=['bound','radius','plain'][(i+k)%3];api['method']=arm
        B,log=api['optimum'](G,n,r['d']);assert B==r['B']
        t=time.perf_counter()
        tests=[]
        for cap in (B-1,B):
            z,c,dt=api['solve'](G,n,r['d'],cap,arm)
            assert set(map(int,z or {}))==set(map(int,r['plain'][cap-B+1][0] or {}))
            tests.append([c,dt])
        R[arm]=[log,tests]
    out.append(R)
json.dump(out,open('strong.json','w'))
for arm in ('bound','radius','plain'):
    for j in range(2):
        print(arm,j,sum(c['states'] for R in out for c,t in R[arm][j]),sum(t for R in out for c,t in R[arm][j]))
for j in range(2):
    print(j,'bound faster than radius',sum(sum(t for c,t in R['bound'][j])<sum(t for c,t in R['radius'][j]) for R in out))
print(time.perf_counter()-start,resource.getrusage(0).ru_maxrss)
