"""Exact counting; no counting result returned after a cap unless another independent factor proves zero."""
from engine import *
from stronger import enabled_span
import json,hashlib
from pathlib import Path
P=Path(__file__).parent

def count_int(rows,vs,bound,b):
    if not rows:return (bound+1)**len(vs)
    rr=rref_z([[r[v] for v in vs]+[r[-1]] for r in rows]);n=len(vs);piv={}
    for r in rr:
        p=next((i for i,v in enumerate(r[:-1]) if v),None)
        if p is None:
            if r[-1]:return 0
        else:piv[p]=r
    free=[j for j in range(n) if j not in piv];free.sort(key=lambda j:-sum(bool(r[j]) for r in piv.values()));rs=list(piv.values());pp=list(piv);memo={}
    mins=[];maxs=[];divs=[]
    for k in range(len(free)+1):
        mins.append([sum(min(0,r[j]*bound) for j in free[k:]) for r in rs]);maxs.append([sum(max(0,r[j]*bound) for j in free[k:]) for r in rs]);divs.append([gcd(r[p],*(r[j] for j in free[k:])) for p,r in zip(pp,rs)])
    def dfs(k,res):
        key=(k,res)
        if key in memo:return memo[key]
        b.take()
        for i,(p,r) in enumerate(zip(pp,rs)):
            if res[i]<mins[k][i]+min(0,r[p]*bound) or res[i]>maxs[k][i]+max(0,r[p]*bound) or res[i]%divs[k][i]:memo[key]=0;return 0
        if k==len(free):return 1
        j=free[k];z=sum(dfs(k+1,tuple(s-v*r[j] for r,s in zip(rs,res))) for v in range(bound+1));memo[key]=z;return z
    return dfs(0,tuple(r[-1] for r in rs))

def count_bool(rows,vs,terms,b):
    polys=tuple(sorted(set(tuple(terms[j] for j in bits(r)) for r in rows if r)));memo={}
    def subst(p,q,v):
        z=set()
        for m in p:
            if m&q:
                if not v:continue
                m^=q
            if m in z:z.remove(m)
            else:z.add(m)
        return tuple(sorted(z))
    def dfs(ps,rem):
        if (0,) in ps:return 0
        ps=tuple(sorted(set(p for p in ps if p)));active=0
        for p in ps:
            for m in p:active|=m
        assert active&~rem==0;factor=1<<(rem&~active).bit_count();rem=active
        if not ps:return factor
        if ps in memo:return factor*memo[ps]
        b.take();counts={}
        forced=next(((next(m for m in p if m),int(0 in p)) for p in ps if sum(m!=0 for m in p)==1 and any(m.bit_count()==1 for m in p)),None)
        if forced:q,v=forced;z=dfs(tuple(subst(p,q,v) for p in ps),rem^q)
        else:
            for p in ps:
                for m in p:
                    for i in bits(m):counts[i]=counts.get(i,0)+1
            q=1<<max(counts,key=lambda i:(counts[i],-i));z=sum(dfs(tuple(subst(p,q,v) for p in ps),rem^q) for v in (0,1))
        memo[ps]=z;return factor*z
    return dfs(polys,sum(1<<v for v in vs))

def count_reach(actions,ids,b):
    q=deque([0]);seen={0}
    while q:
        x=q.popleft();b.take()
        for i in ids:
            e,g,v=actions[i];y=x^e
            if parity(g&x)==v and y not in seen:seen.add(y);q.append(y)
    return len(seen)

def full_span_reachable(actions):
    # Exact sufficient test: build reachable subspace by reversible effects whose translations preserve prior guards.
    # Each new effect enabled somewhere in current span; previous selected moves connect all old states and their translate.
    used=[];ch=Chart([]);changed=True
    while changed:
        changed=False
        for e,g,v in actions:
            if not ch.reduce(e)[0] or parity(g&e) or any(parity(h&e) for _,h,_ in used):continue
            if v and not any(parity(g&x) for x in ch.basis):continue
            used.append([e,g,v]);ch=Chart(used);changed=True
    return len(ch.basis)

def run_count(t,mode,form,cap):
    start=perf_counter_ns();b=Budget(cap);f=t['family'];n=t['n'];data=t[form];factor=mode!='global';parts=[];value=1;unknown=False;closed_proof=None
    if f!='reach':
        rows=rref_z(data) if f=='integer' else rref_f2(data);terms=t.get('terms');gs=groups(n,[row_support(r,f,terms) for r in rows]) if factor else [list(range(n))];gr=group_rows(rows,gs,f,terms);prep=perf_counter_ns()-start
        if gr is None:value=0
        else:
            for vs,rr in zip(gs,gr):
                before=b.used
                try:z=count_int(rr,vs,t['bound'],b) if f=='integer' else count_bool(rr,vs,terms,b)
                except Capped:z=None
                parts.append({'size':len(vs),'count':z,'work':b.used-before})
                if z is None:unknown=True;continue
                value*=z
                if not value:break
    else:
        ch,ids,_=enabled_span(data,t['start']);trans=ch.transform([data[i] for i in ids],t['start']);d=len(ch.basis);gs=groups(d,[bits(e|g) for e,g,v in trans]) if factor else [list(range(d))];prep=perf_counter_ns()-start
        for vs in gs:
            m=sum(1<<v for v in vs);local=[i for i,(e,g,v) in enumerate(trans) if e and e&m];assert all(not (trans[i][0]|trans[i][1])&~m for i in local)
            before=b.used;rank=full_span_reachable([trans[i] for i in local]);proof='full-span' if rank==len(vs) else 'enumeration'
            try:z=1<<rank if rank==len(vs) else count_reach(trans,local,b)
            except Capped:z=None
            parts.append({'size':len(vs),'count':z,'work':b.used-before,'method':proof})
            if z is None:unknown=True;continue
            value*=z
    if unknown and value!=0:value=None
    return dict(task=t['id'],family=f,form=form,mode=mode,kind=t['kind'],count=value,work=b.used,components=[len(vs) for vs in gs],parts=parts,prep_ns=prep,wall_ns=perf_counter_ns()-start)

def main():
    p=P/'count_protocol.json';assert hashlib.sha256(p.read_bytes()).hexdigest()==(P/'COUNT_PROTOCOL.sha256').read_text().split()[0];pr=json.loads(p.read_text());out=[]
    for t in pr['tasks']:
        for form,mode in [('original','factor'),('mixed','global'),('mixed','factor')]:out.append(run_count(t,mode,form,pr['limits'][t['family']]))
        vals={z['count'] for z in out[-3:] if z['count'] is not None};assert len(vals)<=1,(t['id'],out[-3:]);print(t['id'],[(z['mode'],z['count'],z['work'],round(z['wall_ns']/1e6,2)) for z in out[-3:]],flush=True)
    (P/'count_results.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
