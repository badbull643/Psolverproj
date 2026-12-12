"""Second, combinatorial audit. No learner or builder imports."""
from itertools import combinations
from pathlib import Path
from collections import Counter,deque
import json,csv,time
def read(p):return json.loads(Path(p+'.json').read_text())
def rows(p):
    with open(p+'.csv') as f:return list(csv.DictReader(f))
def partition(L,P):return int(''.join('1' if L[i]!=L[j] else '0' for i,j in reversed(P)),2)
def wordbank(A,b):
    stack=[tuple(b)];D={tuple(b):0}
    for x in stack:
        for a in A:
            y=tuple(x[j] for j in a)
            if y not in D:D[y]=D[x]+1;stack.append(y)
    return D
def closures(A,b,P):
    D=wordbank(A,b)
    W={0}
    for col in D:
        x=partition(col,P)
        if x not in W:W.update([a^x for a in W])
    U={0}
    for m in W:
        U.update([x|m for x in U])
    return D,U
def certified_min(U,t):
    # Inclusion-minimal sets of bits at which another hypothesis differs
    candidates=sorted((t^v for v in U if v!=t),key=int.bit_count)
    core=[]
    for c in candidates:
        if not any(k&c==k for k in core):core.append(c)
    yes=[x for x in core if not x&t];no=[x for x in core if x&t]
    assert all(not(x&~t) for x in no)
    assert sum(map(int.bit_count,no))==sum(no).bit_count() if no else True
    # For the within-class obligation, exhaust the closed subrelations for minimum number of probes
    sub=[v for v in U if t|v==v]
    # ranks by longest inclusion chain from top; direct exhaustive check below in tiny census
    height={}
    for x in sorted(sub,key=int.bit_count,reverse=True):
        height[x]=max([h+1 for v,h in height.items() if x|v==v],default=0)
    return height[t]+len(no)
def audit():
    C=Counter();src=read('inputs');log=read('questions');E=read('expressions')
    summary={(r['case'],r['arm']):r for r in rows('learn')}
    for s in src:
        f=s['f'];A,b=s['A'],s['b'];P=list(combinations(range(len(b)),2));pos={p:k for k,p in enumerate(P)}
        D,U=closures(A,b,P)
        assert len(U)==int(next(r for r in rows('setup') if int(r['seed'])==s['seed'])['partitions'])
        C['presentations']+=1
        V=list(U);allmask=(1<<len(V))-1
        # Build answer bitsets only for requested positions.
        masks={}
        for task in s['tasks']:
            k=task['k'];L=task['labels'];case=str(s['seed'])+'_'+str(k);target=partition(L,P)
            if type(k)==int:
                assert target in U
                floor=certified_min(U,target)
                assert int(summary[case,'failure']['minimum'])==floor
                C['certificate_floors']+=1
            if k in ('overt','silent'):assert target not in U
            for arm,R in log[case].items():
                H=R['answers'];steps=R['steps'];assert len(H)==len(steps)+1
                live=allmask;assert [r[:2] for r in H[:2]]==task['seeds']
                for idx,(i,j,y) in enumerate(H):
                    assert y==((L[i]!=L[j])^(k=='conflict' and idx==1))
                    C['paid_answers']+=1
                    p=pos[i,j]
                    if p not in masks:masks[p]=sum(1<<r for r,v in enumerate(V) if v>>p&1)
                    live&=masks[p] if y else ~masks[p]
                    if not idx:continue
                    z=steps[idx-1]
                    if arm!='plain':
                        assert z['state']==('conflict' if not live else 'unique' if live.bit_count()==1 else 'ask')
                        if z['state']=='unique':assert partition(z['answer'],P)==V[live.bit_length()-1]
                    if z['state']=='ask':
                        a,c=z['pair'];assert idx==len(H)-1 or H[idx+1][:2]==[a,c]
                        assert (z['first'][a]==z['first'][c])!=(z['second'][a]==z['second'][c])
                        for key in ('first','second'):
                            W=z[key];assert all((W[u]!=W[v])==e for u,v,e in H[:idx+1])
                            if arm!='plain':assert partition(W,P) in U
                        C['witness_questions']+=1
                if k=='silent' and arm!='plain':
                    assert steps[-1]['state']=='unique' and partition(steps[-1]['answer'],P)!=target
                    C['silent_unique_wrong']+=1
            if not E[case]:continue
            r=E[case]['repair']
            for z in r['log']:
                w=z['mask'];d=min([j for c,j in D.items() if sum(v for i,v in enumerate(c) if w>>i&1)%2],default=None)
                assert d==(len(z['chosen']) if 'chosen' in z else None)
                C['shortest_or_impossible']+=1
                if type(k)==int:C['on_support_'+str(w.bit_count())]+=1
    return C
def tiny():
    checks=0
    for m in range(128):
        X=[0]+[j+1 for j in range(7) if m>>j&1]
        D=list({x^y for x,y in combinations(X,2)})
        # brute possible tests, tuples and teaching samples
        U={0}
        for x in range(8):
            c=sum(((x&y).bit_count()%2)<<i for i,y in enumerate(D))
            U.update([v|c for v in U])
        for t in U:
            P={0}
            for i,x in enumerate(D):
                if not t>>i&1:P.update([x^y for y in P])
            proposed=len(P).bit_length()-1+len({min(p^x for p in P) for i,x in enumerate(D) if t>>i&1})
            opt=min(z.bit_count() for z in range(1<<len(D)) if all((v^t)&z for v in U if v!=t))
            assert proposed==opt;checks+=1
    return checks
if __name__=='__main__':
    start=time.perf_counter_ns();C=audit();C['tiny_pairs']=tiny()
    Path('audit.json').write_text(json.dumps(C,sort_keys=True)+'\n')
    print(C,time.perf_counter_ns()-start,'ns')
