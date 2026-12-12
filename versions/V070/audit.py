"""Independent identities by a finite tensor grid and independent transcript checks."""
import json, csv, itertools
from collections import Counter
from pathlib import Path
from time import perf_counter_ns as ns
C=Counter()
def read(s):return json.loads(Path(s+'.json').read_text())
def apply(op,l,r):
    return l*r if op=='*' else l+r if op=='+' else l-r
def ev(x,v):
    if isinstance(x,int):return v[x]
    return apply(x[0],ev(x[1],v),ev(x[2],v))
def deg(x,v):
    if isinstance(x,int):return v[x]
    p,q=deg(x[1],v),deg(x[2],v)
    return tuple(a+b if x[0]=='*' else max(a,b) for a,b in zip(p,q))
def leaves(e):
    if isinstance(e,int):return 1
    assert e[0] in '+-*'
    return leaves(e[1])+leaves(e[2])
def proof():
    primary=read('proof');alltasks=read('extra');control=read('control')
    for k,task in alltasks.items():
        L,R,O=task['given'];K=k.replace('_','')
        base=[2,3,5,7,11,13];Z=[]
        for v in [base]+[[(-1 if j==i else a) for j,a in enumerate(base)] for i in range(6)]+[[int(j==i) for j in range(6)] for i in range(6)]+[[1]*6,[0]*6]:
            den=ev(L,v)
            if den:Z.append(([ev(o,v) for o in O],ev(R,v)//den))
        methods=[r for a,r in task.items() if a!='given']+list(control[k].values())
        if K in primary:
            methods.extend(primary[K][a] for a in ('plain','need','inv','need_inv'))
        status=set();sizes=set()
        for r in methods:
            e=r['expr']
            for i,j,H in r['clauses']:
                assert Z[i][1]!=Z[j][1] and H==[z for z,(a,b) in enumerate(zip(Z[i][0],Z[j][0])) if a!=b]
                C['clauses']+=1
            if e is None:
                if r['bad'] is not None:
                    v=r['bad'];a,b=ev(L,v),ev(R,v)
                    assert b and (a==0 or b%a)
                    status.add('refuted')
                else:status.add('exhausted')
            else:
                sizes.add(leaves(e));assert leaves(e)<=4
                status.add('proved')
                C['expression_checks']+=1
        assert len(sizes)<=1 and len(status)==1
        C[next(iter(status))]+=1
        B=[tuple(int(i==j) for j in range(6)) for i in range(6)]
        A=deg(L,B);M=list(deg(R,B));Odeg=[deg(o,B) for o in O]
        for r in methods:
            if r['expr'] is not None:
                H=deg(r['expr'],Odeg)
                M=[max(x,a+b) for x,a,b in zip(M,A,H)]
        Q=primary[K]['division']['polynomial'] if K in primary else None
        if Q is not None:
            for E,c in Q:M=[max(x,a+b) for x,a,b in zip(M,A,E)]
        for v in itertools.product(*(range(m+1) for m in M)):
            obs=[ev(o,v) for o in O];a=ev(L,v);b=ev(R,v)
            for r in methods:
                if r['expr'] is not None:assert a*ev(r['expr'],obs)==b
            if Q is not None:
                import math
                assert a*sum(c*math.prod(x**h for x,h in zip(v,E)) for E,c in Q)==b
            C['grid_points']+=1
        if K in primary:assert (Q is None)==('refuted' in status)
        for name,other in [('need_inv','support'),('need_root_inv','exact')]:
            C[name+'_same_work']+=task[name]['work'].get('tries',0)==control[k][other]['work'].get('tries',0)
def check_questions():
    # Regenerate geometry independently by enumerating normals in underlying coordinates.
    import random
    R=read('query');table=read('catalog');reports=read('repair')
    for key,info in table.items():
        d,i,known,wide=map(int,key.split('_'));n=2**d
        p=random.Random(71200+2*d+i).sample(range(n),n)
        P=list(itertools.combinations(range(n),2))
        U={0};Z={}
        for k,(x,y) in enumerate(P):Z.setdefault(p[x]^p[y],[]).append(k)
        if known:
            x,y=info['direction'];delta=p[x]^p[y];Z={delta:Z[delta]}
        for E in Z.values():
            for a in range(1,n):
                for t in (0,1):
                    G=[k for k in E if all((a&p[j]).bit_count()%2==t for j in P[k])]
                    if len(G)==n//4:U.add(sum(2**k for k in G))
            if wide:
                for size in (1,3):
                    for J in itertools.combinations(E,size):U.add(sum(2**k for k in J))
        assert len(U)==info['size']
        # First eligible pair, opposite labels on same pair.
        q=next(iter(next(iter(Z.values()))))
        live=U
        for response in [True,False]:live={m for m in live if bool(m>>q&1)==response}
        assert not live
        C['conflicting_transcripts']+=1
        for cid,D in R.items():
            if not cid.startswith(key+'_'):continue
            truth=D['truth'];assert truth in U
            assert reports[cid]['quadratic']['status']==('impossible' if 'triple' in cid else 'solved')
            for arm,result in D.items():
                if arm=='truth':continue
                C['query_runs']+=1
                assert truth==result['answer']
                log=result['log'];C['paid_answers']+=len(log)
                pos=neg=0
                for j,(k,y,*_) in enumerate(log):
                    assert y==bool(truth>>k&1) and not ((pos|neg)>>k&1)
                    if y:pos|=1<<k
                    else:neg|=1<<k
                    if 'exit' in result and str(j+1) in result['exit']:
                        a,b=result['exit'][str(j+1)]
                        assert a!=b and all(m in U and not (m&neg) and m&pos==pos for m in (a,b))
                        C['ambiguities']+=1
                if arm in ('closure','scan'):
                    if arm=='scan':assert len(log)==len(P)
                    classes=list(range(n))
                    for k,yes in log:
                        if yes:
                            x,y=P[k];classes[y]=classes[x]
                    denied={tuple(sorted((classes[P[k][0]],classes[P[k][1]]))) for k,yes in log if not yes}
                    assert denied==set(itertools.combinations(sorted(set(classes)),2))
                    if arm=='closure':C['closure_excess']+=len(log)-len(denied)-truth.bit_count()
                    continue
                assert [m for m in U if not (m&neg) and m&pos==pos]==[truth]
                if not truth:assert len(log)==len(Z)*(n//2 if wide else d)
    bank=read('inherited/questions')
    for s in read('inherited/inputs'):
        for t in s['tasks']:
            if t['k']!='silent':continue
            name=str(s['seed'])+'_silent';old=read('old')[name];L=t['labels']
            P=list(itertools.combinations(range(len(L)),2))
            prefix=bank[name]['balanced']['answers'];tr=bank[name]['balanced']['steps'][-1]['answer']
            assert all((L[i]!=L[j])==diff for i,j,diff in prefix)
            i,j=old['hit'];assert L[i]==L[j] and sum(L[i]==L[j] for i,j in P)==1
            asked=[P[k] for k in old['new']]
            assert not set(asked)&{(x,y) for x,y,b in prefix}
            assert any((L[i]==L[j])!=(tr[i]==tr[j]) for i,j in asked)
            assert reports[name]['protect']['status']=='solved'
            C['replay_cases']+=1
if __name__=='__main__':
    z=ns();proof();check_questions()
    print(dict(C));print('audit ms',(ns()-z)/1e6)
    Path('audit.json').write_text(json.dumps(C,sort_keys=True)+'\n')
