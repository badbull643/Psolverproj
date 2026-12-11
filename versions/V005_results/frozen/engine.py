"""Exact Boolean polynomial conservation synthesis. Standard library, no state enumeration in synthesis."""
from collections import Counter
from itertools import combinations
from math import comb


def xor(a,b): return a ^ b

def mul(a,b):
    out=set()
    for x in a:
        for y in b:
            z=x|y
            if z in out: out.remove(z)
            else: out.add(z)
    return out

def bits(m):
    while m:
        b=m&-m;yield b.bit_length()-1;m^=b

def term(m): return ''.join(chr(97+i) for i in bits(m)) or '1'
def poly(p): return ' + '.join(term(m) for m in sorted(p,key=lambda m:(m.bit_count(),m))) or '0'
def val(p,x): return sum((m&x)==m for m in p)&1

def subst_m(m,F):
    p={0}
    for i in bits(m): p=mul(p,F[i])
    return p

def subst(p,F):
    out=set()
    for m in p: out^=subst_m(m,F)
    return out

def maps(t):
    n=t['n'];out=[]
    for updates in t['rules']:
        F=[{1<<i} for i in range(n)]
        for i,p in updates.items(): F[int(i)]=set(p)
        out.append(F)
    return out

def apply(t,x,k):
    z=x
    for i,p in t['rules'][k].items():
        b=1<<int(i)
        z=(z&~b)|(b if val(p,x) else 0)
    return z

def endpoint(t,m): return int((m&t['start'])==m)^int((m&t['target'])==m)

def verify(t,terms,separator=True):
    """Independent expansion of whole polynomial using Counter parity, not rank/column synthesis."""
    if not isinstance(terms,list) or not terms or len(set(terms))!=len(terms): return False
    if any(type(m)!=int or m<=0 or m >= 1<<t['n'] or m.bit_count()>t['degree'] for m in terms): return False
    for F in maps(t):
        accum=Counter(terms)
        for m in terms:
            p={0}
            for i in bits(m):
                c=Counter(x|y for x in p for y in F[i]);p={x for x,v in c.items() if v%2}
            accum.update(p)
        if any(v%2 for v in accum.values()): return False
    return not separator or val(terms,t['start'])!=val(terms,t['target'])

class Engine:
    def __init__(self,t):
        self.t=t;self.F=maps(t);self.seen=set();self.basis={};self.events=[];self.lemmas=[];self.certificate=None
        self.columns=0;self.residual_terms=0;self.eliminations=0;self.xor_term_work=0
    def signature(self,m):
        # Uniqueness of square-free ANF makes zero residual an exact global identity.
        return {(j,q) for j,F in enumerate(self.F) for q in subst_m(m,F)^{m}}
    def reduce(self,s,p):
        s=set(s);p=set(p)
        while s:
            k=max(s)
            if k not in self.basis: break
            a,b=self.basis[k];self.eliminations+=1;self.xor_term_work+=len(s)+len(a)+len(p)+len(b);s^=a;p^=b
        return s,p
    def add(self,m,detail=True):
        if type(m)!=int or not 0<m<1<<self.t['n'] or m.bit_count()>self.t['degree']:raise ValueError('invalid feature')
        if m in self.seen:
            e={'feature':m,'kind':'duplicate','rank':len(self.basis)}
        else:
            self.seen.add(m);s=self.signature(m);self.columns+=1;self.residual_terms+=len(s)
            r,p=self.reduce(s,{m})
            e={'feature':m,'kind':'independent','rank':len(self.basis),'residual_size':len(s),'reduced_size':len(r)}
            if detail:
                e['residual_sample']=[list(x) for x in sorted(s)[:4]]
                e['reduced_sample']=[list(x) for x in sorted(r)[:4]]
                e['pivot']=list(max(r)) if r else None
            if r:
                self.basis[max(r)]=(r,p);e['rank']=len(self.basis)
            else:
                q=sorted(p);sep=bool(sum(endpoint(self.t,x) for x in q)%2)
                if not verify(self.t,q,sep):raise RuntimeError('conservation proof rejected')
                e.update(kind='separator' if sep else 'lemma',relation=q)
                self.lemmas.append(q)
                if sep:self.certificate=q
        if detail:self.events.append(e)
        return e
    def work(self):
        return dict(columns=self.columns,residual_terms=self.residual_terms,eliminations=self.eliminations,xor_term_work=self.xor_term_work,rank=len(self.basis),lemmas=len(self.lemmas))

def dictionary(t):
    for d in range(1,t['degree']+1):
        for v in combinations(range(t['n']),d): yield sum(1<<i for i in v)

def structural(t):
    # Public rule syntax only. Prior bonus for monomials in coordinate updates or their differences.
    c=Counter()
    for i in range(t['n']):c[1<<i]+=1
    for rule in t['rules']:
        for i,p in rule.items():
            for m in set(p)^{1<<int(i)}:
                if m and m.bit_count()<=t['degree']: c[m]+=1
    return dict(c)

def completions(t,p,seen):
    n=t['n'];d=t['degree'];k=p.bit_count();last=p.bit_length();remaining=n-last
    if k>d:return 0
    total=sum(comb(remaining,j) for j in range(min(remaining,d-k)+1))-(p==0)
    return total-sum((m&((1<<last)-1))==p for m in seen)

def allowed(t,p,seen):
    # Token n is end-of-monomial. No complete feature is pruned except exact duplicate.
    n=t['n'];out=[]
    if p and p not in seen:out.append(n)
    if p.bit_count()<t['degree']:
        out.extend(i for i in range(p.bit_length(),n) if completions(t,p|(1<<i),seen)>0)
    return sorted(out)

def prior_mass(t,p,seen,bonus):
    n=t['n'];k=p.bit_count();last=p.bit_length();remain=n-last;d=t['degree'];mask=(1<<last)-1
    # A degree penalty gives finite mass to every unseen feature; bonus never excludes any.
    mass=sum(comb(remain,j)*(.25**(k+j)) for j in range(min(remain,d-k)+1))-(p==0)
    mass-=sum(.25**m.bit_count() for m in seen if (m&mask)==p)
    mass+=sum(2.0*v for m,v in bonus.items() if m not in seen and (m&mask)==p)
    return max(0.,mass)

def priors(t,p,seen,bonus,choices):
    n=t['n'];return {i:(.25**p.bit_count()+2*bonus.get(p,0) if i==n else prior_mass(t,p|1<<i,seen,bonus)) for i in choices}


def reverse_features(t,F,j,q):
    """Exact candidate row support, not a full-column preview.

    Restrict variables outside q to zero. This preserves the coefficient of q.
    Products of restricted coordinate polynomials can be nonzero only if each
    factor is nonzero. Enumerate those supports, plus the identity monomial q.
    """
    n=t['n'];d=t['degree'];R=[{p for p in z if p&~q==0} for z in F[j]]
    avail=[i for i,z in enumerate(R) if z];out=set();count=pairs=0
    def walk(pos,m,P,k):
        nonlocal count,pairs
        if k==d:return
        for z in range(pos,len(avail)):
            i=avail[z];s=m|1<<i;pairs+=len(P)*len(R[i]);Q=mul(P,R[i]);count+=1
            if (q in Q)^(s==q):out.add(s)
            if Q:walk(z+1,s,Q,k+1)
    walk(0,0,{0},0)
    # If the identity monomial q did not have a nonzero product, its residual
    # coefficient is still 1; the recursion can skip it after a zero prefix.
    if q and q.bit_count()<=d:
        P={0}
        for i in bits(q):pairs+=len(P)*len(R[i]);P=mul(P,R[i])
        if q not in P:out.add(q)
        else:out.discard(q)
    return out,count,pairs


class ObstructionPrior:
    """Soft hints from exact uncancelled coefficient obligations.

    A matching term can cancel a particular row; it need not make a separator.
    Never masks a new feature or computes its full residual column in advance.
    """
    def __init__(self,t,F):
        self.t=t;self.F=F;self.base=structural(t);self.evidence=Counter();self.cache={}
        self.rows=0;self.candidates=0;self.products=0
    def observe(self,e):
        if e['kind']!='independent' or not e.get('pivot'):return
        # The nonzero reduced pivot is a precise obligation for this combination.
        j,q=e['pivot'];key=(j,q)
        if key not in self.cache:
            found,n,k=reverse_features(self.t,self.F,j,q);self.cache[key]=found
            self.rows+=1;self.candidates+=n;self.products+=k
        for m in self.cache[key]:self.evidence[m]+=1
    def bonus(self):
        b=self.base.copy()
        for m,v in self.evidence.items():b[m]=b.get(m,0)+min(v,3)*2
        return b
    def work(self):return dict(reverse_rows=self.rows,reverse_candidates=self.candidates,reverse_product_pairs=self.products)
