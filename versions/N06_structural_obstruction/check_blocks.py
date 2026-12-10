"""Construct and validate witness-tree certificates for T30/T31.
Only standard library. The random tests supplement, not replace, the proof.
"""
from itertools import combinations, product
from random import Random

def ends(s):
    return set.intersection(*(set(e) for e in s))

def private_pair(A,B,U,later):
    for f,g in product(A,B):
        candidates = [(v,) for v in f if v not in U] if f==g else [(v,w) for v in f if v not in U and v not in g for w in g if w not in U and w not in f]
        for L in candidates:
            if all(any(set(e).isdisjoint(L) for e in s) for s in later):
                return f,g,L
    raise AssertionError(('no private pair',A,B,U,later))

def build(word):
    p=q=1; t=len(word)+1; R=[(0,0,t-1)]
    for i in reversed(range(t-1)):
        if word[i]=='P':
            for j in range(q):R.append((p,j,i));p+=1
        else:
            for j in range(p):R.append((j,q,i));q+=1
    return R

def validate(word,S,choices):
    R=build(word); assert len(R)==len(choices)
    X={}; Q={}
    for (p,q,i),e in zip(R,choices):
        assert e in S[i]; X.setdefault(p,set()).update(e)
        c=set(e); comps=Q.setdefault(q,[])
        new=[]
        for h in comps:
            if h&c:c|=h
            else:new.append(h)
        new.append(c); Q[q]=new
    for p,q,i in R:
        col={e for c in Q[q] for e in combinations(sorted(c&X[p]),2)}
        assert col and col<=set(S[i]),(word,S,choices,p,q,i,col)

def one_p(a,b,S):
    word='Q'*a+'P'+'Q'*b; R=build(word); U=set().union(*(ends(s) for s in S[:a])); t=len(S)
    if b==0:
        f,e,L=private_pair(S[a],S[-1],U,[])
        # private_pair returns one leaf for equal edges; no avoidance is needed then.
        early={0:None,1:None} if f==e else {0:L[0],1:L[1]}
        choices=[e if i==t-1 else f if i==a else next(z for z in S[i] if early[p] not in z) for p,q,i in R]
    else:
        B=[];V=set().union(*(set(e) for s in S for e in s))
        for s in S[a+1:]:
            # A bad v has some u such that all edges avoiding v lie inside U+u.
            bad={v for v in V-U if any(all(v in e or set(e)<=U|{u} for e in s) for u in V-{v})}
            assert len(bad)<=1
            B.extend(bad)
        W=U|set(B);f=next(e for e in S[a] if not set(e)<=W)
        v=next(x for x in f if x not in W);u=next(x for x in f if x!=v)
        late={j:next(e for e in S[j] if v not in e and not set(e)<=U|{u}) for j in range(a+1,t)}
        avoid={0:v}; by_q={}
        for p,q,i in R:
            if i>a:by_q[q]=late[i]
            elif i==a:avoid[p]=next(x for x in by_q[q] if x not in U|{u,v})
        choices=[late[i] if i>a else f if i==a else next(e for e in S[i] if avoid[p] not in e) for p,q,i in R]
    validate(word,S,choices)

def two_p(b,S):
    word='PP'+'Q'*b; R=build(word); later=S[2:]
    # Directly search for private representatives; the report proves they exist.
    f,g,L=private_pair(S[0],S[1],set(),later)
    choices=[(f,g)[i] if i<2 else next(e for e in S[i] if set(e).isdisjoint(L)) for p,q,i in R]
    validate(word,S,choices)

def main():
    rng=Random(3012026); ntests=0; two=0
    for r in range(4,11):
        t=r-1; d=(r-2)*(r-3)//2+1
        for a in range(t-1):
            b=t-2-a
            for rep in range(100):
                n=max(d+1, 2*r+2);E=list(combinations(range(n),2))
                S=[]
                for i in range(t):
                    if rng.random()<.5:
                        c=rng.randrange(n);S.append(tuple(sorted(rng.sample([e for e in E if c in e],d))))
                    else:S.append(tuple(sorted(rng.sample(E,d))))
                one_p(a,b,S);ntests+=1
        if r>=5:
            b=r-4
            for rep in range(200):
                n=max(d+1,2*r+2);E=list(combinations(range(n),2));S=[]
                for i in range(t):
                    if rng.random()<.5:
                        c=rng.randrange(n);S.append(tuple(rng.sample([e for e in E if c in e],d)))
                    else:S.append(tuple(rng.sample(E,d)))
                two_p(b,S);two+=1
    # At d=4 force both K2,2 and mixed K2,2/star cases; include disjoint first sets.
    E=list(combinations(range(8),2));K=((0,2),(0,3),(1,2),(1,3));J=((2,4),(2,5),(3,4),(3,5))
    for late in [(K,J),(K,tuple((j,4) for j in (0,1,2,3))),(K,K)]:
        for _ in range(1000):
            A=tuple(rng.sample(E,4));B=tuple(rng.sample([e for e in E if e not in A],4));two_p(1,[A,B,*late]);two+=1
    print('Single-P constructed witness certificates:',ntests)
    print('Two-P constructed witness certificates:',two)
    print('All labelled relation checks passed.')
if __name__=='__main__':main()
