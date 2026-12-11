import itertools as it, time
from collections import defaultdict
from functools import lru_cache
class Cap(Exception): pass

def eval_factor(f,a):
    t=tuple(a[v] for v in f['scope'])
    if f['kind']=='table': return t in f['allowed_set']
    z=sum(x*c for x,c in zip(t,f['coeff']))-f['rhs']
    return z==0 if f['kind']=='sum' else z%f['mod']==0

def prepare(c):
    return [dict(f,allowed_set=set(map(tuple,f.get('allowed',[])))) for f in c['factors']]

def order(c,kind,w):
    n=c['n']; fs=[set(f['scope']) for f in c['factors']]; left=set(range(n)); done=set(); out=[]
    adj=[set().union(*(s-{v} for s in fs if v in s)) for v in range(n)]
    while left:
        scores=[]
        for v in sorted(left):
            if kind=='minfill':
                ns=adj[v]&left; pairs=list(it.combinations(sorted(ns),2)); w['order_checks']+=len(pairs)+1
                score=(sum(b not in adj[a] for a,b in pairs),len(ns),v)
            else:
                p=done|{v}; r=left-{v}; live=set(); opened=0
                for s in fs:
                    w['order_checks']+=1
                    if s&r: live.update(s&p)
                    if v in s and not s&done: opened+=1
                score=(len(live),opened,v)
            scores.append(score)
        v=min(scores)[-1]; out.append(v); left.remove(v); done.add(v)
        if kind=='minfill':
            ns=adj[v]&left
            for a in ns: adj[a].update(ns-{a})
    return out

class Machine:
    def __init__(self,c,seq,w):
        self.d=c['d']; self.n=c['n']; self.seq=seq; self.w=w; self.steps=[[] for _ in seq]; pos={v:i for i,v in enumerate(seq)}; initial=[]; self.bad=False
        for j,f in enumerate(c['factors']):
            idx=sorted(range(len(f['scope'])),key=lambda i:pos[f['scope'][i]]); k=len(idx); kind=f['kind']; m=f.get('mod')
            if kind=='table':
                z=0
                for row in f['allowed']:
                    code=0
                    for i in idx: code=code*self.d+row[i]; w['encoding_items']+=1
                    z|=1<<code
                initial.append(z)
                for t,i in enumerate(idx):
                    block=self.d**(k-t-1); self.steps[pos[f['scope'][i]]].append((j,kind,block,(1<<block)-1,0))
                if not z:self.bad=True
            else:
                co=[f['coeff'][i] for i in idx]; initial.append(f['rhs'] if kind=='sum' else f['rhs']%m)
                for t,i in enumerate(idx):
                    lo=sum(min(0,a*(self.d-1)) for a in co[t+1:]); hi=sum(max(0,a*(self.d-1)) for a in co[t+1:]); w['encoding_items']+=k-t
                    self.steps[pos[f['scope'][i]]].append((j,kind,co[t],(lo,hi) if kind=='sum' else m,t==k-1))
            if not k:
                if kind!='table' and initial[-1]!=0:self.bad=True
                initial[-1]=0
        self.start=tuple(initial)
    def next(self,i,s,a):
        w=self.w; w['branches']+=1
        if w['branches']>w['cap']: raise Cap
        z=list(s); w['state_slots']+=len(z)
        for j,k,c,h,last in self.steps[i]:
            w['factor_updates']+=1
            if k=='table':
                v=(s[j]>>(a*c))&h
                if not v:return None
                z[j]=v if c>1 else 0
            elif k=='sum':
                v=s[j]-a*c
                if not h[0]<=v<=h[1]:return None
                z[j]=v
            else:
                v=(s[j]-a*c)%h
                if last and v:return None
                z[j]=v
        return tuple(z)

def memo(m):
    @lru_cache(None)
    def rec(i,s):
        m.w['memo_misses']+=1
        if i==m.n:return 1
        z=0
        for a in range(m.d):
            t=m.next(i,s,a)
            if t is not None:z+=rec(i+1,t)
        return z
    return 0 if m.bad else rec(0,m.start)

def quotient(m):
    if m.bad:return dict(count=0,marginals=[[0]*m.d for _ in m.seq],signature_widths=[],residual_widths=[],witness=None)
    layer={m.start:0}; widths=[1]; edges=[]; rejected=False; zero_prefix=[False]
    for i in range(m.n):
        nxt={}; e=[]
        for s in layer:
            row=[]
            for a in range(m.d):
                t=m.next(i,s,a)
                if t is None:row.append(-1); rejected=True
                else:
                    if t not in nxt:nxt[t]=len(nxt)
                    row.append(nxt[t])
            e.append(tuple(row))
        edges.append(e); layer=nxt; widths.append(len(layer)); zero_prefix.append(rejected)
    ids=[1]*widths[-1]; diagrams=[None]*m.n; residual_widths=[0]*(m.n+1); residual_widths[-1]=int(bool(ids))+int(zero_prefix[-1]); suffix=[0,1]
    counts=[None]*(m.n+1); counts[-1]=suffix
    for i in range(m.n-1,-1,-1):
        unique={}; rows=[(0,)*m.d]; new=[]
        for row in edges[i]:
            key=tuple(0 if j==-1 else ids[j] for j in row); m.w['minimize_edges']+=len(key)
            if not any(key):q=0
            else:
                if key not in unique:unique[key]=len(rows);rows.append(key)
                q=unique[key]
            new.append(q)
        ids=new; diagrams[i]=rows; residual_widths[i]=len(set(ids)|({0} if zero_prefix[i] else set())); counts[i]=[sum(suffix[j] for j in row) for row in rows]; suffix=counts[i]
    root=ids[0]; count=counts[0][root]; marginals=[[0]*m.d for _ in m.seq]; pref={root:1}; witness=[0]*m.n if count else None; cur=root
    for i,v in enumerate(m.seq):
        nxt=defaultdict(int)
        for q,p in pref.items():
            for a,j in enumerate(diagrams[i][q]):
                m.w['query_edges']+=1
                if counts[i+1][j]:marginals[v][a]+=p*counts[i+1][j];nxt[j]+=p
        pref=nxt
        if witness is not None:
            a=next(a for a,j in enumerate(diagrams[i][cur]) if counts[i+1][j]); witness[v]=a;cur=diagrams[i][cur][a]
    return dict(count=count,marginals=marginals,signature_widths=widths,residual_widths=residual_widths,witness=witness,diagram_nodes=sum(map(len,diagrams)),diagram=dict(order=m.seq,root=root,rows=diagrams))

def ve(c,seq,w):
    d=c['d']; fs=[]; const=1
    def charge(n):
        w['cells']+=n
        if w['cells']>w['cap']:raise Cap
    for f in prepare(c):
        s=tuple(f['scope']); charge(d**len(s)); tab={}
        for t in it.product(range(d),repeat=len(s)):
            a=dict(zip(s,t)); w['factor_evals']+=1
            if eval_factor(f,a):tab[t]=1
        fs.append((s,tab))
    for v in seq:
        bucket=[(s,t) for s,t in fs if v in s]; fs=[(s,t) for s,t in fs if v not in s]
        if not bucket:const*=d;continue
        s=tuple(sorted(set().union(*(set(s) for s,t in bucket))-{v})); u=(v,)+s; charge(d**len(u)); inds=[([u.index(x) for x in p],t) for p,t in bucket]; out={}
        for y in it.product(range(d),repeat=len(s)):
            total=0
            for a in range(d):
                z=(a,)+y; p=1
                for ix,t in inds:
                    w['factor_evals']+=1;p*=t.get(tuple(z[i] for i in ix),0)
                    if not p:break
                total+=p
            if total:out[y]=total
        if not s:const*=out.get((),0)
        else:fs.append((s,out))
        if not const:return 0
    for s,t in fs:const*=t.get((),0)
    return const

def run(c,arm,cap):
    w=defaultdict(int,cap=cap); t=time.perf_counter(); stage='order'; result={}; pre=0
    try:
        seq=order(c,'minfill' if arm.startswith('VE') else 'frontier',w) if arm.endswith(('discovered','minfill')) else list(range(c['n']))
        stage='encoding'; m=None if arm.startswith('VE') else Machine(c,seq,w); pre=time.perf_counter()-t; stage='solve'
        if arm.startswith('VE'):result={'count':ve(c,seq,w)}
        elif arm.startswith('memo'):result={'count':memo(m)}
        else:result=quotient(m)
        stage='validation'
        if result.get('witness') is not None:assert all(eval_factor(f,result['witness']) for f in prepare(c))
        if 'marginals' in result:assert all(sum(row)==result['count'] for row in result['marginals'])
        status='exact'
    except Cap:status='unknown';result={}
    return dict(id=c['id'],arm=arm,status=status,stage=stage,pre_ms=pre*1000,ms=(time.perf_counter()-t)*1000,work=dict(w),order=seq,**result)
