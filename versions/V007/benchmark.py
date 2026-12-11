import json,sys
from pathlib import Path
from engine import *
ROOT=Path(__file__).parent

def main():
    pr=json.loads((ROOT/'protocol.json').read_text());p=ROOT/'results.json';out=json.loads(p.read_text()) if p.exists() else []
    for t in pr['tasks'][len(out):len(out)+int(sys.argv[1]) if len(sys.argv)>1 else None]:
        print(t['id'],end=' ',flush=True)
        exact=affine(t,pr['affine_cap'],keep=True);sol=exact.pop('solutions');g=graph_exact(t)
        if g and exact['status']=='exact':assert g['minimum']==exact['minimum']
        row=dict(task=t['id'],split=t['split'],family=t['family'],affine=exact,graph=g,feasible_supports=len(sol),runs=[])
        m=mix(t,71900+len(out));assert rref(equations(t),len(t['columns']))==rref(equations(m),len(t['columns']))
        for cap in pr['caps']:
            for rep,T in [('original',t),('mixed',m)]:
                for mode in ('raw','pair','canonical'):
                    z=search(T,mode,cap=cap,collect=rep=='original' and mode=='raw' and cap==pr['caps'][-1]);z.update(mode=mode,representation=rep,cap=cap,rank='gain');row['runs'].append(z)
                if rep=='original' and cap==pr['caps'][-1]:
                    for rank in ('index','oracle'):
                        if rank=='oracle' and exact['status']!='exact':continue
                        z=search(T,'raw',rank,cap,oracle=sol);z.update(mode='raw',representation=rep,cap=cap,rank=rank);row['runs'].append(z)
                    z=search(T,'raw','gain',cap,partition=False);z.update(mode='raw',representation=rep,cap=cap,rank='gain-unpartitioned');row['runs'].append(z)
        for z in row['runs']:
            if z['status']=='solved':assert valid(t,z['support'])
            if z['status']=='excluded-within-bound':assert not sol and not (g and g['minimum'] is not None and g['minimum']<=t['bound'])
            if exact['status']=='exact' and z['status']!='unknown':assert (z['status']=='solved')==bool(sol)
        if exact['status']=='exact':
            primary=next(z for z in row['runs'] if z['mode']=='raw' and z['representation']=='original' and z['cap']==pr['caps'][-1] and z['rank']=='gain')
            audit=[]
            for d in primary['decisions']:
                S,A=d['selected'],d['available'];extensions=[x for x in sol if x&S==S and not x&~(S|A)]
                if not extensions:continue
                cand=d['choices'];viable=[i for i in cand if any(x>>i&1 for x in extensions)]
                assert viable
                audit.append(dict(selected=S,available=A,choices=cand,viable=viable,extensions=len(extensions),min_remaining={str(i):min((x^S).bit_count() for x in extensions if x>>i&1) for i in viable}))
            row['audit']=audit
        out.append(row);print(exact['status'],exact.get('minimum'),[(z['mode'],z['status'][0]) for z in row['runs'] if z['cap']==pr['caps'][-1] and z['representation']=='original' and z['rank']=='gain'],flush=True)
        p.write_text(json.dumps(out,indent=2)+'\n')
    print('complete',len(out))
if __name__=='__main__':main()
