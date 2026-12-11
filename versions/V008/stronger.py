"""Post-primary exact stronger baselines. Not a prospective comparison."""
from engine import *
import heapq,json
from pathlib import Path
P=Path(__file__).parent

def int_free(rows,vs,bound,b):
    rr=rref_z([[r[v] for v in vs]+[r[-1]] for r in rows]);n=len(vs);piv={}
    for r in rr:
        p=next((i for i,v in enumerate(r[:-1]) if v),None)
        if p is None:
            if r[-1]:return 'no',None
        else:piv[p]=r
    free=[j for j in range(n) if j not in piv];free.sort(key=lambda j:-sum(bool(r[j]) for r in piv.values()))
    rs=list(piv.values());pp=list(piv);x=[0]*n
    # interval and gcd necessary conditions on pivot equation with bounded free vars
    mins=[];maxs=[];divs=[]
    for k in range(len(free)+1):
        mins.append([sum(min(0,r[j]*bound) for j in free[k:]) for r in rs]);maxs.append([sum(max(0,r[j]*bound) for j in free[k:]) for r in rs]);divs.append([gcd(r[p],*(r[j] for j in free[k:])) for p,r in zip(pp,rs)])
    def dfs(k,res):
        b.take()
        for i,(p,r) in enumerate(zip(pp,rs)):
            if res[i]<mins[k][i]+min(0,r[p]*bound) or res[i]>maxs[k][i]+max(0,r[p]*bound) or res[i]%divs[k][i]:return False
        if k==len(free):
            for p,r,z in zip(pp,rs,res):x[p]=z//r[p]
            return True
        j=free[k]
        for v in range(bound+1):
            x[j]=v
            if dfs(k+1,[z-v*r[j] for r,z in zip(rs,res)]):return True
        return False
    try:ok=dfs(0,[r[-1] for r in rs])
    except Capped:return 'unknown',None
    return ('yes',x) if ok else ('no',None)

def int_method(t,factor,cap):
    start=perf_counter_ns();b=Budget(cap);rows=rref_z(t['mixed']);gs=groups(t['n'],[row_support(r,'integer') for r in rows]) if factor else [list(range(t['n']))];gr=group_rows(rows,gs,'integer');prep=perf_counter_ns()-start;x=[0]*t['n'];status='yes'
    if gr is None:status='no'
    else:
        for vs,rr in zip(gs,gr):
            st,w=int_free(rr,vs,t['bound'],b)
            if st=='no':status='no';break
            if st=='unknown':status='unknown';continue
            for i,v in zip(vs,w):x[i]=v
    if status=='yes':assert int_valid(t['mixed'],x) and all(0<=v<=t['bound'] for v in x)
    return dict(task=t['id'],mode='free-factor' if factor else 'free-global',status=status,witness=x if status=='yes' else None,work=b.used,prep_ns=prep,wall_ns=perf_counter_ns()-start)

def enabled_span(actions,s):
    """Least overapproximation of effects of potentially enabled actions."""
    selected=[];ids=set();steps=0
    while True:
        new=[]
        for i,(e,g,v) in enumerate(actions):
            steps+=1
            if i not in ids and (parity(g&s)==v or any(parity(g&a[0]) for a in selected)):
                new.append(i)
        if not new:return Chart(selected),sorted(ids),steps
        for i in new:ids.add(i);selected.append(actions[i])

def greedy(actions,s,t,ids,b):
    # Greedy best-first, complete without cap; no shortest-path claim.
    pq=[((s^t).bit_count(),0,s)];pred={s:None};stamp=0
    while pq:
        _,_,x=heapq.heappop(pq)
        if x==t:
            path=[]
            while pred[x] is not None:x,i=pred[x];path.append(i)
            return 'yes',path[::-1]
        try:b.take()
        except Capped:return 'unknown',None
        for i in ids:
            e,g,v=actions[i];y=x^e
            if parity(g&x)==v and y not in pred:
                pred[y]=(x,i);stamp+=1;heapq.heappush(pq,((y^t).bit_count(),stamp,y))
    return 'no',None

def reach_method(t,factor,cap):
    start=perf_counter_ns();b=Budget(cap);actions=t['mixed'];s=t['start'];tar=t['mixed_target'];ch,ids,checks=enabled_span(actions,s);z,tc=ch.reduce(tar^s);d=len(ch.basis)
    # Excluded actions are never enabled on this affine overapproximation, so transform only retained actions.
    trans=ch.transform([actions[i] for i in ids],s);gs=groups(d,[bits(e|g) for e,g,v in trans]) if factor else [list(range(d))];prep=perf_counter_ns()-start;status='yes';path=[]
    if z:status='no'
    else:
        for vs in gs:
            m=sum(1<<i for i in vs);local=[i for i,(e,g,v) in enumerate(trans) if e and e&m];assert all((trans[i][0]|trans[i][1])&~m==0 for i in local)
            st,p=greedy(trans,0,tc&m,local,b)
            if st=='no':status='no';break
            if st=='unknown':status='unknown';continue
            path.extend(ids[i] for i in p)
    if status=='yes':assert reach_valid(actions,s,tar,path)
    return dict(task=t['id'],mode='enabled-greedy-factor' if factor else 'enabled-greedy-global',status=status,witness=path if status=='yes' else None,work=b.used,enable_checks=checks,prep_ns=prep,wall_ns=perf_counter_ns()-start)

def main():
    pr=json.loads((P/'protocol.json').read_text());out=[]
    for t in pr['tasks']:
        if t['family']=='boolean':continue
        for f in (False,True):
            z=(int_method if t['family']=='integer' else reach_method)(t,f,pr['limits'][t['family']]);assert z['status'] in ('unknown',t['truth']);out.append(z)
        print(t['id'],[(z['mode'],z['status'],z['work'],round(z['wall_ns']/1e6,2)) for z in out[-2:]],flush=True)
    (P/'stronger_results.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
