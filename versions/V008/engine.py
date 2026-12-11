"""Exact finite factorization, with all search caps returning unknown.
No model, grading witness, original coordinates or mixing map used by mixed solvers.
"""
from fractions import Fraction
from math import gcd,lcm
from collections import deque
from itertools import product
from time import perf_counter_ns

class Capped(Exception):pass
class Budget:
    def __init__(self,limit):self.limit=limit;self.used=0
    def take(self):
        if self.used>=self.limit:raise Capped
        self.used+=1

def bits(x):
    while x:
        q=x&-x;yield q.bit_length()-1;x^=q

def parity(x):return x.bit_count()&1

def xor(xs):
    z=0
    for x in xs:z^=x
    return z

def rref_z(rows):
    a=[list(map(Fraction,r)) for r in rows];i=0
    if not a:return []
    for j in range(len(a[0])):
        k=next((k for k in range(i,len(a)) if a[k][j]),None)
        if k is None:continue
        a[i],a[k]=a[k],a[i];p=a[i][j];a[i]=[v/p for v in a[i]]
        for k in range(len(a)):
            if k!=i and a[k][j]:
                p=a[k][j];a[k]=[v-p*w for v,w in zip(a[k],a[i])]
        i+=1
        if i==len(a):break
    # primitive integral representative of each rational row, preserving equations, NOT row lattice
    return [[int(v*lcm(*(w.denominator for w in r))) for v in r] for r in a[:i]]

def rref_f2(rows):
    a=[r for r in rows if r];i=0
    if not a:return []
    # constant coordinate (bit zero) last, but do pivot on it
    for j in list(range(1,max(a).bit_length()))+[0]:
        k=next((k for k in range(i,len(a)) if a[k]>>j&1),None)
        if k is None:continue
        a[i],a[k]=a[k],a[i]
        for k in range(len(a)):
            if k!=i and a[k]>>j&1:a[k]^=a[i]
        i+=1
        if i==len(a):break
    return a[:i]

def groups(n,edges):
    p=list(range(n))
    def root(i):
        while p[i]!=i:p[i]=p[p[i]];i=p[i]
        return i
    for edge in edges:
        v=list(edge)
        if v:
            for j in v[1:]:p[root(j)]=root(v[0])
    out={}
    for i in range(n):out.setdefault(root(i),[]).append(i)
    return sorted(out.values())

def row_support(row,family,terms=None):
    if family=='integer':return [i for i,a in enumerate(row[:-1]) if a]
    return list(bits(sum(1<<i for i in set(j for k in bits(row) for j in bits(terms[k])))))

def group_rows(rows,gs,family,terms=None):
    owner={v:i for i,g in enumerate(gs) for v in g};out=[[] for g in gs]
    for r in rows:
        s=row_support(r,family,terms)
        if not s:
            if (r[-1] if family=='integer' else r):return None
            continue
        ii={owner[v] for v in s};assert len(ii)==1
        out[ii.pop()].append(r)
    return out

def int_valid(rows,x):return all(sum(a*v for a,v in zip(r[:-1],x))==r[-1] for r in rows)
def bool_valid(rows,terms,x):return all(not parity(sum(1<<j for j in bits(r) if x&terms[j]==terms[j])) for r in rows)

def int_solve(rows,vs,bound,budget):
    if not rows:return 'yes',[0]*len(vs),None
    rr=[[r[v] for v in vs]+[r[-1]] for r in rows]
    for r in rr:
        a,b=r[:-1],r[-1];d=gcd(*a)
        if (not d and b) or (d and b%d) or b<sum(min(0,bound*v) for v in a) or b>sum(max(0,bound*v) for v in a):return 'no',None,{'row':r}
    # exact meet-in-middle over bounded assignments; enumerates only halves, not whole product
    k=len(vs)//2;cols=list(zip(*(r[:-1] for r in rr)));target=tuple(r[-1] for r in rr);zero=(0,)*len(rr)
    def gen(cc,j=0,s=zero,p=()):
        if j==len(cc):budget.take();yield s,p;return
        c=cc[j]
        for v in range(bound+1):
            yield from gen(cc,j+1,s,p+(v,))
            s=tuple(a+b for a,b in zip(s,c))
    left={}
    try:
        for s,p in gen(cols[:k]):left[s]=p
        for s,p in gen(cols[k:]):
            need=tuple(a-b for a,b in zip(target,s))
            if need in left:return 'yes',list(left[need]+p),None
    except Capped:return 'unknown',None,None
    return 'no',None,{'mitm_exhausted':True}

def bool_solve(rows,vs,terms,budget):
    polys=[frozenset(terms[j] for j in bits(r)) for r in rows if r]
    def subst(p,q,v):
        z=set()
        for m in p:
            if m&q:
                if not v:continue
                m^=q
            if m in z:z.remove(m)
            else:z.add(m)
        return frozenset(z)
    def dfs(ps,x):
        budget.take()
        if frozenset([0]) in ps:return None
        ps=[p for p in ps if p]
        if not ps:return x
        # Dynamic branching by weighted term incidence; forced single-variable equations first.
        forced=next(((next(m for m in p if m),int(0 in p)) for p in ps if sum(m!=0 for m in p)==1 and any(m.bit_count()==1 for m in p)),None)
        if forced:
            q,v=forced;return dfs([subst(p,q,v) for p in ps],x|(q if v else 0))
        count={}
        for p in ps:
            for m in p:
                for i in bits(m):count[i]=count.get(i,0)+1
        q=1<<max(count,key=lambda i:(count[i],-i))
        for v in (0,1):
            y=dfs([subst(p,q,v) for p in ps],x|(q if v else 0))
            if y is not None:return y
        return None
    try:x=dfs(polys,0)
    except Capped:return 'unknown',None,None
    return ('no',None,{'dfs_exhausted':True}) if x is None else ('yes',x,None)

# Linear chart for reachable affine subspace; columns are independent selected effects.
class Chart:
    def __init__(self,actions):
        self.piv={};self.basis=[]
        for effect,g,v in actions:
            z,c=self.reduce(effect)
            if z:
                i=len(self.basis);self.basis.append(effect);self.piv[z.bit_length()-1]=(z,c^(1<<i))
    def reduce(self,x):
        c=0;z=x
        for p,(v,b) in sorted(self.piv.items(),reverse=True):
            if z>>p&1:z^=v;c^=b
        return z,c
    def lift(self,c):return xor(self.basis[i] for i in bits(c))
    def transform(self,actions,start):
        out=[]
        for e,g,v in actions:
            z,c=self.reduce(e);assert not z
            out.append([c,sum(parity(g&b)<<i for i,b in enumerate(self.basis)),v^parity(g&start)])
        return out

def reach_valid(actions,start,target,path):
    x=start
    for i in path:
        if not 0<=i<len(actions):return False
        e,g,v=actions[i]
        if parity(g&x)!=v:return False
        x^=e
    return x==target

def bfs(actions,s,t,ids,budget):
    # actions already restricted by valid decomposition; no other component changes relevant bits
    pred={s:None};q=deque([s])
    while q:
        x=q.popleft()
        if x==t:
            path=[]
            while pred[x] is not None:
                x,i=pred[x];path.append(i)
            return 'yes',path[::-1],None
        try:budget.take()
        except Capped:return 'unknown',None,None
        for i in ids:
            e,g,v=actions[i]
            if parity(g&x)==v and x^e not in pred:
                pred[x^e]=(x,i);q.append(x^e)
    return 'no',None,{'closed':sorted(pred)}

def solve(task,mode,form,limit):
    start=perf_counter_ns();b=Budget(limit);fam=task['family'];n=task['n'];data=task[form];terms=task.get('terms');out={'task':task['id'],'family':fam,'kind':task['kind'],'mode':mode,'form':form};prep=None;parts=[];witness=None;proof=None
    if fam!='reach':
        rows=data
        if mode in ('canonical','factored'):
            rows=rref_z(rows) if fam=='integer' else rref_f2(rows)
        gs=groups(n,[row_support(r,fam,terms) for r in rows]) if mode in ('factored','raw-factor') else [list(range(n))]
        gr=group_rows(rows,gs,fam,terms);prep=perf_counter_ns()-start
        status='yes';witness=[0]*n if fam=='integer' else 0
        if gr is None:status='no';proof={'constant_conflict':True}
        else:
            unknown=False
            for vs,rr in zip(gs,gr):
                before=b.used
                if fam=='integer':st,x,cert=int_solve(rr,vs,task['bound'],b)
                else:st,x,cert=bool_solve(rr,vs,terms,b)
                parts.append({'variables':vs,'status':st,'work':b.used-before})
                if st=='no':status='no';proof={'variables':vs,'rows':rr,'detail':cert};break
                if st=='unknown':unknown=True;continue
                if fam=='integer':
                    for v,val in zip(vs,x):witness[v]=val
                else:witness|=x
            if status!='no' and unknown:status='unknown'
        if status=='yes':assert (int_valid(data,witness) if fam=='integer' else bool_valid(data,terms,witness))
        else:witness=None
        weight=sum(len(row_support(r,fam,terms)) for r in rows)
    else:
        actions=data;s=task['start'];t=task['target'] if form=='original' else task['mixed_target'];chart=None;status='yes';proof=None;witness=[]
        if mode in ('span','factored'):
            chart=Chart(actions);z,tc=chart.reduce(t^s);trans=chart.transform(actions,s);d=len(chart.basis);sc=0
        else:z=0;tc=t;sc=s;trans=actions;d=n
        gs=groups(d,[bits(e|g) for e,g,v in trans]) if mode in ('factored','raw-factor') else [list(range(d))]
        # Guards with zero effect are self-loops; can drop. Other guards/effects all in one component.
        owner={v:i for i,vs in enumerate(gs) for v in vs};aa=[[] for _ in gs]
        for j,(e,g,v) in enumerate(trans):
            if e:
                ii={owner[k] for k in bits(e|g)} if mode in ('factored','raw-factor') else {0};assert len(ii)==1;aa[ii.pop()].append(j)
        prep=perf_counter_ns()-start
        if z:status='no';proof={'outside_span':z,'basis':chart.basis}
        else:
            unknown=False
            for vs,ids in zip(gs,aa):
                m=sum(1<<v for v in vs);before=b.used;st,path,cert=bfs(trans,sc&m,tc&m,ids,b)
                parts.append({'variables':vs,'actions':ids,'status':st,'work':b.used-before})
                if st=='no':status='no';proof={'variables':vs,'actions':ids,'detail':cert,'basis':chart.basis if chart else None};break
                if st=='unknown':unknown=True;continue
                witness.extend(path)
            if status!='no' and unknown:status='unknown'
        if status=='yes':assert reach_valid(data,s,t,witness)
        else:witness=None
        weight=sum((e|g).bit_count() for e,g,v in trans)
    out.update(status=status,witness=witness,proof=proof,components=[len(g) for g in gs],parts=parts,work=b.used,weight=weight,prep_ns=prep,wall_ns=perf_counter_ns()-start)
    return out
