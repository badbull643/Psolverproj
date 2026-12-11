import experiment as e
from pathlib import Path
import time,json,hashlib

def run(gs,m,shrink):
    m.add('recursive_calls');cut=len(gs)//2;A=e.flat(gs[:cut]);B=e.flat(gs[cut:]);shared=sorted(e.vs(A)&e.vs(B));learn=[]
    while True:
        b=e.dpll(B+tuple(learn),m)
        if b is None:
            m.events.append(dict(type='terminal',A=A,B=B,learn=learn,depth=0));return None
        cube=tuple(v if b[v] else -v for v in shared)
        a=e.dpll(A+tuple((x,) for x in cube),m)
        if a is not None:
            ans=dict(b);ans.update(a);assert e.sat(A+B,ans);return ans
        core=list(cube)
        if shrink:
            for x in cube:
                trial=[y for y in core if y!=x]
                if e.dpll(A+tuple((y,) for y in trial),m) is None:core=trial
        lemma=e.norm(-x for x in core);assert lemma not in learn
        m.events.append(dict(type='lemma',A=A,B=B,cube=cube,core=core,lemma=lemma,depth=0,b=b,prior=list(learn)))
        m.add('learned_lemmas');m.add('learned_literals',len(lemma));learn.append(lemma)

def main():
    assert hashlib.sha256(Path('ABLATION_PROTOCOL.json').read_bytes()).hexdigest()==Path('ABLATION_PROTOCOL.sha256').read_text().split()[0]
    results=[]
    for rep in range(3):
        for inst in e.instances():
            gs=inst['groups'];cs=e.flat(gs)
            for name in (['flat_cube','flat_core'] if rep%2==0 else ['flat_core','flat_cube']):
                m=e.Meter();t=time.perf_counter();a=None
                try:
                    a=run(gs,m,name=='flat_core');status='UNSAT' if a is None else 'SAT'
                except e.Cap:status='CAPPED'
                elapsed=(time.perf_counter()-t)*1000
                if a is not None:assert e.sat(cs,a)
                if inst['expected'] and status!='CAPPED':assert status==inst['expected']
                results.append(dict(name=inst['name'],method=name,rep=rep,status=status,ms=elapsed,counts=dict(m.c),depth=m.depth,events=m.events if rep==0 else [],model=a if rep==0 else None))
            print(rep,inst['name'],[(x['method'],x['status'],round(x['ms'],1)) for x in results[-2:]],flush=True)
        Path('ablation_results.json').write_text(json.dumps(results,separators=(',',':')))
if __name__=='__main__':main()
