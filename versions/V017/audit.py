"""Independent semantic pair-closure evaluator; audit saved vectors and witnesses."""
import json,itertools as it,pathlib,time
P=pathlib.Path(__file__).parent

def verify_case(c):
    masks=c['masks'];n=len(masks);full=(1<<c['worlds'])-1;src=c['src']; goal=c['goal'];
    # independent: derive every consequent of each possible unary/binary intersection, including redundant implications
    table={}
    for i in range(n):
        for j in range(i,n):
            z=masks[i]&masks[j]
            table[i,j]=sum(1<<h for h,v in enumerate(masks) if z&~v==0)
    rule_set=set(tuple(r) for r in c['rules'])
    expected={(i,j,h) for (i,j),out in table.items() for h in range(n) if h not in (i,j) and out>>h&1 and (i==j or not ((table[i,i]|table[j,j])>>h&1))}
    assert rule_set==expected
    # Independent worklist processes each unordered pair once, never uses rules list.
    def solve(s,ban):
        b=sum(1<<a for a in ban);seen=sum(1<<a for a in s)&~b;queue=list(s);done=[];pairs=0
        while queue:
            a=queue.pop();done.append(a)
            for j in done:
                pairs+=1
                new=table[min(a,j),max(a,j)]&~seen&~b
                seen|=new
                while new:
                    bit=new&-new;new-=bit;queue.append(bit.bit_length()-1)
        return seen,pairs
    count=0; pairs=0; start=time.perf_counter();
    for i,(s,b) in enumerate(c['scenarios']):
        ref,p=solve(s,b);pairs+=p
        claimed=sum(1<<h for h,v in enumerate(c['vector']) if v>>i&1)
        assert ref==claimed,(c['name'],i)
        count+=n
    t_ref=time.perf_counter()-start
    # Independent proof support and minimal violation set duality, from each recorded witness and all subset masks.
    nss=1<<len(src); hits=0; edges=0; traces=0; necessary_checks=0
    proof={int(h):ab for h,ab in c['proof'].items()}
    reach=set(c['reachable']);
    assert set(src)|set(proof)==reach
    done=set(src)
    for h,ab in proof.items():
        assert set(ab)<=done and masks[ab[0]]&masks[ab[1]]&~masks[h]==0
        done.add(h)
    # Use all worlds, route any false target through false children to a false source.
    for h in reach:
        bad=full&~masks[h]
        witnesses=c['semantic_obligations'][str(h)]
        for ed,w in witnesses.items():
            assert not masks[h]>>w&1
            assert int(ed)==sum(1<<k for k,a in enumerate(src) if not masks[a]>>w&1)
            edges+=1
        for s in range(nss):
            predicted=all(s&int(e) for e in witnesses)
            actual=any(s&v==v for v in c['semantic_supports'][h])
            assert predicted==actual
            hits+=1
        for w in range(c['worlds']):
            if not bad>>w&1:continue
            a=h
            while a not in src:
                a=next(v for v in proof[a] if not masks[v]>>w&1)
                traces+=1
            assert not masks[a]>>w&1
        # Necessary source of parent must be necessary for at least one child (unless root premise)
        if h in proof:
            for k in range(len(src)):
                deleted=(nss-1)^(1<<k)
                if not any(v&deleted==v for v in c['semantic_supports'][h]):
                    assert any(not any(v&deleted==v for v in c['semantic_supports'][a]) for a in proof[h]);necessary_checks+=1
    return dict(case=c['name'],decisions=count,reference_pair_checks=pairs,reference_seconds=t_ref,source_support_checks=hits,semantic_edge_witnesses=edges,false_trace_steps=traces,necessary_parent_child_checks=necessary_checks,verified_rules=len(rule_set))
if __name__=='__main__':
    r=json.loads((P/'results.json').read_text()); start=time.perf_counter();out=[verify_case(c) for c in r]
    total={k:sum(x[k] for x in out) for k in out[0] if k!='case'}
    print(total,'audit seconds',time.perf_counter()-start)
    (P/'audit_results.json').write_text(json.dumps({'cases':out,'totals':total,'total_seconds':time.perf_counter()-start},indent=2)+'\n')
