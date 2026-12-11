"""Independent signed-bitmask DPLL, not importing experiment implementation."""
import json,time,collections,functools,sys
from pathlib import Path
I={x['name']:x for x in json.loads(Path('instances.json').read_text())};R=json.loads(Path(sys.argv[1] if len(sys.argv)>1 else 'results.json').read_text());C=collections.Counter();t=time.perf_counter()
def canonical(cs):return tuple(sorted(set(tuple(sorted(c)) for c in cs)))
@functools.lru_cache(None)
def solve(cs):
    C['distinct_queries']+=1
    clauses=tuple((sum(1<<(x-1) for x in set(c) if x>0),sum(1<<(-x-1) for x in set(c) if x<0)) for c in cs)
    def go(p,n):
        C['reference_nodes']+=1
        while True:
            units=[];best=None;changed=False
            for a,b in clauses:
                if a&p or b&n:continue
                aa=a&~n;bb=b&~p;u=aa|bb
                if not u:return False
                if u&(u-1)==0 and not (aa and bb):units.append((aa,bb))
                if best is None or u.bit_count()<best.bit_count():best=u
            if best is None:return True
            for a,b in units:
                if a&n or b&p:return False
                if a&~p or b&~n:changed=True
                p|=a;n|=b
            if not changed:break
        bit=best&-best
        return go(p|bit,n) or go(p,n|bit)
    return go(0,0)
def is_sat(cs):C['queries']+=1;return solve(canonical(cs))
def check_model(cs,model):
    m={int(k):v for k,v in model.items()};assert all(any(m[abs(l)]==(l>0) for l in c) for c in cs)
def vals(cs):return {abs(l) for c in cs for l in c}
for name,inst in I.items():
    cs=[c for g in inst['groups'] for c in g];truth='SAT' if is_sat(cs) else 'UNSAT';C['instances']+=1
    if inst['expected']:assert truth==inst['expected']
    for r in (r for r in R if r['name']==name):
        if r['status']!='CAPPED':assert r['status']==truth;C['decisions']+=1
        else:C['caps']+=1
        if r['model'] is not None:check_model(cs,r['model']);C['full_models']+=1
        for e in r['events']:
            A=e['A'];B=e['B']
            if e['type']=='lemma':
                core=e['core'];cube=e['cube'];lemma=e['lemma'];assert set(core)<=set(cube) and set(lemma)=={-x for x in core}
                assert {abs(l) for l in cube}==vals(A)&vals(B)
                check_model(B+e['prior'],e['b']);check_model([[x] for x in cube],e['b']);assert not any(e['b'][str(abs(l))]==(l>0) for l in lemma)
                assert not is_sat(A+[[l] for l in core]);C['lemma_certificates']+=1
                if r['method'] in ('recursive_core','flat_core'):
                    for x in core:assert is_sat(A+[[l] for l in core if l!=x]);C['minimality_checks']+=1
                C['witness_checks']+=1
            else:
                assert not is_sat(B+e['learn']);C['terminal_checks']+=1
                # Each learned clause justified in its precise A context
                for l in e['learn']:assert not is_sat(A+[[-x] for x in l]);C['terminal_lemma_checks']+=1
        if r['rep']==0 and name.startswith('parity_unsat') and r['method'] in ('recursive_cube','recursive_core','flat_cube','flat_core'):
            n=int(name.rsplit('_',1)[-1]);ls=[e['lemma'] for e in r['events'] if e['type']=='lemma' and e['depth']==0];assert len(ls)==2**(n-1) and all(len(l)==n for l in ls);C['parity_checks']+=1
C['elapsed_ms']=round((time.perf_counter()-t)*1000,3);Path(sys.argv[2] if len(sys.argv)>2 else 'audit_results.json').write_text(json.dumps(C,indent=2));print(json.dumps(C,indent=2))
