"""Post-run independent literal audit. Never modifies the frozen source,
protocol, learned definition, or original solver output."""
import itertools,json,time
from pathlib import Path
from psolve import typed_preferences as N,preference_learning as L,outcome_learning as O,reasoning as R,evidence_allocation as E,recursive_bounds as D,terms as T,task_population as Q,costed_bounds as C
from v165_experiment import PROTOCOL,input_data,get_names,ROOT
from v163_experiment import cap

def read(k):return json.loads((ROOT/(k+'.json')).read_text())
def main():
    start=time.monotonic()
    a=read('acquisition');s=read('summary');names=get_names();names['V165']=read('frozen_policy')
    assert a['name']==names['V165']==s['acquisition']['name'];keys=N.read_name(names['V165'])
    m=json.loads(Path('runs/v164_development/measured_preferences.json').read_text())
    pairs=O.validate_labels(m['labels']);all_exprs=tuple(L.grammar(4,(2,)))
    def fields(e):return {e[1]} if e[0]=='field' else set().union(*(fields(x) for x in e[1:]))
    exprs=tuple(e for e in all_exprs if 0 not in fields(e))
    for e,r in zip(all_exprs,a['grammar_audit']):
        assert R.decode(r['expression'])==e and r['information']['fields']==sorted(fields(e))
        assert r['information']['ok']==(0 not in fields(e))
    assert len(all_exprs)==len(a['grammar_audit']) and len(exprs)==a['components']
    assert len(exprs)==len(a['component_evidence'])
    ids={e['id'] for e in a['task_events']}
    for e,r in zip(exprs,a['component_evidence']):
        assert R.decode(r['expression'])==e and r['task'] in ids
        assert r['signs']==[(L.literal(e,x)>L.literal(e,y))-(L.literal(e,x)<L.literal(e,y)) for x,y,_,_ in pairs]
    def k(ks,r):return tuple(L.literal(e,r) for e in ks)
    def rank(i,j):
        ks=(exprs[i],) if j<0 else (exprs[i],exprs[j])
        fails=[p for p in pairs if not k(ks,p[0])<k(ks,p[1])]
        ties=sum(k(ks,p[0])==k(ks,p[1]) for p in pairs)
        return (sum(p[2] for p in fails),sum(p[3] for p in fails),len(fails),ties,sum(L.complexity(e) for e in ks),i,j)
    best=min(rank(i,j) for i in range(len(exprs)) for j in (-1,*range(len(exprs))) if i!=j)
    assert list(best)==a['score'] and a['task'] in ids
    i,j=best[-2:];assert keys==((exprs[i],) if j<0 else (exprs[i],exprs[j]))
    assert a['unsatisfied_pairs']==[j for j,(x,y,_,_) in enumerate(pairs) if k(keys,x)>=k(keys,y)]
    assert a['tied_pairs']==[j for j,(x,y,_,_) in enumerate(pairs) if k(keys,x)==k(keys,y)]
    certs=0;decisions=0;ties=0;proxy=0;source_deferred=0;source_verified=0;by_arm={}
    for label in PROTOCOL['transfer']:
        data=None if label=='source_cap2' else input_data(label)
        for v,n in names.items():
            z=read(label+'_'+v);cer=z['certificate']
            if label=='source_cap2':
                assert z['verified']=={'upper':D.Verifier().verify_source(cap(),{'N':2},cer).root_upper if cer else None}
                if cer:certs+=1;source_verified+=1
                else:source_deferred+=1
            else:
                g,es,origin,_,_=data;vv=E.verify(len(g),es,cer);assert vv==z['verified'];certs+=1
                proxy+=C.metrics({},vv['replay'])
                if origin:
                    t,p=origin;w=frozenset(x for i,x in enumerate(g) if cer['witness']['mask']>>i&1)
                    assert T.fast(t.args[-1])(dict(p,**{t.args[0].args[0]:w}))
            for d in z['stats']['decisions']:
                assert d['policy']==n['name'];rows=d['rows'];decisions+=1
                if v=='V165':
                    best_key=min(k(keys,r) for r in rows);b=sorted(r[0] for r in rows if k(keys,r)==best_key)
                    assert b==d['preferred'] and min(b)==d['chosen'] and d['tie']==(len(b)>1)
                    ties+=d['tie']
                else:assert min(rows,key=lambda r:L.key_for(L.read_name(n)[2],r))[0]==d['chosen']
            assert z['paid']<=PROTOCOL['work_cap']
            by_arm[v]=by_arm.get(v,0)+len(z['stats']['decisions'])
    diag=read('relabeling');count=0
    for d in diag['trials']:
        rows=d['rows'];ren=d['renamed'];mp=dict(d['mapping']);inv={v:k for k,v in mp.items()}
        assert len(mp)==len(inv)==len(rows) and set(mp)=={r[0] for r in rows}
        expect=[(mp[r[0]],*r[1:]) for r in rows]
        assert [tuple(r) for r in ren]==(expect[::-1] if d['order_reversed'] else expect)
        def minimizers(rr):
            b=min(k(keys,r) for r in rr)
            return sorted(r[0] for r in rr if k(keys,r)==b)
        a1=minimizers(rows);a2=minimizers(ren)
        assert a1==d['best']==d['mapped_best']==sorted(inv[x] for x in a2)
        assert min(a1)==d['typed_dispatch'] and inv[min(a2)]==d['mapped_typed_dispatch']
        for v in ['V163','V164']:
            ks=L.read_name(names[v])[2]
            assert min(rows,key=lambda r:L.key_for(ks,r))[0]==d['baseline_choices'][v]
            assert inv[min(ren,key=lambda r:L.key_for(ks,r))[0]]==d['mapped_choices'][v]
        count+=1
    assert count==diag['tests']
    out=dict(checked_certificates=certs,checked_decisions=decisions,decisions_by_arm=by_arm,typed_ties=ties,
        independent_root_replay_proxy=proxy,source_verified=source_verified,source_deferred=source_deferred,
        verified_components=len(exprs),rejected=len(all_exprs)-len(exprs),composed_candidates=len(exprs)**2,
        checked_relabel_trials=count,wall_seconds=time.monotonic()-start)
    (ROOT/'replay_summary.json').write_text(json.dumps(out,indent=1,sort_keys=True)+'\n')
    print(json.dumps(out,indent=1,sort_keys=True))
if __name__=='__main__':main()
