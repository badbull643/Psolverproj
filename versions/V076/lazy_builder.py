"""Generate the secondary arm with one marked patch to frozen code."""
from pathlib import Path
s=Path('engine.py').read_text()
old="""        if f not in G:G[f]=column(f,X);K['eval']+=len(X)
        Y,Z=G[f]"""
new="""        if f not in G and cuts:
            lo=None;hi=None;tmp={}
            for rec in cuts:
                K['projection_calls']+=1
                for x in bits(rec[-1]):
                    if x not in tmp:tmp[x]=value(f,X[x])
                vals=[tmp[x] for x in bits(rec[-1])]
                lo=max(lo,min(vals)) if lo is not None else min(vals)
                hi=min(hi,max(vals)) if hi is not None else max(vals)
                if lo>=hi:break
            if lo>=hi:
                K['lazy_pruned']+=1;K['eval']+=len(tmp);continue
            Y=[tmp[x] if x in tmp else value(f,row) for x,row in enumerate(X)]
            K['eval']+=len(X);bucket={}
            for x,v in enumerate(Y):bucket[v]=bucket.get(v,0)|(1<<x)
            acc=0;Z=[]
            for v in sorted(bucket)[:-1]:
                acc|=bucket[v]
                if lo<=v<hi:Z.append((v,acc))
            if not Z:continue
            l=0;r=len(Z)-1
        else:
            if f not in G:G[f]=column(f,X);K['eval']+=len(X)
            Y,Z=G[f]
            l=0;r=len(Z)-1
        if learn and f[0]=='raw' and l<=r:"""
old+="""
        l=0;r=len(Z)-1
        if learn and l<=r:"""
assert s.count(old)==1
Path('lazy.py').write_text(s.replace(old,new))
