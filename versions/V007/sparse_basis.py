"""Exploratory basis optimization after primary benchmark. Exact row operations, heuristic objective."""
import json,time
from pathlib import Path
from engine import *
ROOT=Path(__file__).parent

def sparsify(t,cap):
    start=time.perf_counter_ns();n=len(t['columns']);r=rref(equations(t),n);initial=sum(s.bit_count() for s,b in r);work=n*t['rows']*2;steps=0
    # Greedy strict improvement to total coefficient weight. Never change the affine rowspace.
    while True:
        best=None
        if work+len(r)*(len(r)-1)>cap:break
        for i,(a,b) in enumerate(r):
            for j,(c,d) in enumerate(r):
                if i==j:continue
                work+=1;delta=a.bit_count()-(a^c).bit_count()
                if delta>0 and (best is None or (delta,-i,-j)>best[0]):best=((delta,-i,-j),i,j)
        if best is None:break
        _,i,j=best;a,b=r[i];c,d=r[j];r[i]=(a^c,b^d);steps+=1
    assert rref(r,n)==rref(equations(t),n)
    T=dict(t,rows=len(r),columns=[sum(((s>>i)&1)<<j for j,(s,b) in enumerate(r)) for i in range(n)],target=sum(b<<j for j,(s,b) in enumerate(r)))
    return T,dict(initial_weight=initial,final_weight=sum(s.bit_count() for s,b in r),work=work,steps=steps,wall_ns=time.perf_counter_ns()-start)

def main():
    pr=json.loads((ROOT/'protocol.json').read_text());out=[]
    for ix,t in enumerate(pr['tasks']):
        if t['split']!='test':continue
        T=mix(t,71900+ix);cap=300000
        S,p=sparsify(T,cap//3);z=search(S,cap=cap-p['work']);assert z['status']!='solved' or valid(t,z['support']);out.append(dict(task=t['id'],basis=p,search=z,combined_work=p['work']+z['work_total'],combined_wall_ns=p['wall_ns']+z['wall_ns']))
    (ROOT/'sparse_basis_results.json').write_text(json.dumps(out,indent=2)+'\n');print(Counter(x['search']['status'] for x in out),sum(x['basis']['initial_weight'] for x in out),sum(x['basis']['final_weight'] for x in out),sum(x['combined_work'] for x in out),sum(x['combined_wall_ns'] for x in out)/1e9)
if __name__=='__main__':main()
