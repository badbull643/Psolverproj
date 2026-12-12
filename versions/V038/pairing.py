from pathlib import Path
import json,time
src=Path('compact.py').read_text().split("if __name__")[0]
src=src.replace("if method=='intersection':","""if method=='pair':
            S={x for x,v in P}
            anchor=P[0][0]
            choices=sorted(x^anchor for x in S if (x^anchor).bit_count()==1)
            q=next((v for v in choices if all((x^v) in S for x in S)),None)
            if not q:raise Cap('no pair')
        elif method=='intersection':""")
api={};exec(src,api)
out=[]
for n,m,P in json.load(open('polys.json')):
    a=api['design'](P,m,'pair');t=time.perf_counter()
    if a[0]=='ok':assert api['audit'](a[4],P)==a[1]
    out.append(a+[time.perf_counter()-t])
json.dump(out,open('pair.json','w'))
print([(a[0],a[1]) for a in out],sum(a[3] for a in out),sum(a[-1] for a in out))
