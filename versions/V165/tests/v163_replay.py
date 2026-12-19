"""Post-run independent replay of frozen V163 development artifacts.
This audit was written after the run; it neither selects nor modifies policy.
"""
import json
from pathlib import Path
from psolve import preference_learning as L, evidence_allocation as E, recursive_bounds as D, terms as T, reasoning as R, task_population as Q, costed_bounds as C
from v163_experiment import input_of,cap,PROTOCOL
ROOT=Path('runs/v163_development')
def read(k):return json.loads((ROOT/(k+'.json')).read_text())
def main():
    a=read('acquisition');s=read('summary');name=read('frozen_policy');width,pos,keys=L.read_name(name)
    assert a['name']==name==s['acquisition']['name']
    traces=[d for k in PROTOCOL['training'] for d in read(k+'_teacher')['stats']['decisions']]
    pairs=L.obligations([(d['rows'],d['chosen']) for d in traces],width,pos)
    assert a['support']==Q.digest(pairs) and a['pairs']==len(pairs)
    assert len(a['candidate_evidence'])==a['candidates']
    grammar=tuple(L.grammar(width,pos));remaining=set(range(len(pairs)));event_ids={e['id'] for e in a['task_events']}
    for i,e in enumerate(a['candidate_evidence']):
        expr=R.decode(e['expression']);assert expr==grammar[i] and e['task'] in event_ids
        assert e['bad']==[j for j,(x,y) in enumerate(pairs) if L.literal(expr,y)<L.literal(expr,x)]
        assert e['good']==[j for j,(x,y) in enumerate(pairs) if L.literal(expr,x)<L.literal(expr,y)]
    for i,step in enumerate(a['steps']):
        expr=R.decode(step['expression']);assert expr==keys[i] and step['task'] in event_ids
        options=[(-len(remaining.intersection(e['good'])),L.complexity(grammar[j]),j) for j,e in enumerate(a['candidate_evidence']) if not remaining.intersection(e['bad']) and remaining.intersection(e['good'])]
        rank=min(options);assert expr==grammar[rank[-1]] and -rank[0]==step['resolved']
        remaining-=set(a['candidate_evidence'][rank[-1]]['good']);assert len(remaining)==step['remaining']
    assert not remaining and all(L.key_for(keys,x)<L.key_for(keys,y) for x,y in pairs)
    trials=0;choices=0
    for label in PROTOCOL['training']+PROTOCOL['transfer']:
        data=None if label=='source_cap2' else input_of(label)
        for arm in (('teacher',) if label in PROTOCOL['training'] else ('learned','teacher')):
            z=read(label+'_'+arm);c=z['certificate']
            if data is None:
                upper=D.Verifier().verify_source(cap(),{'N':2},c).root_upper if c else None;assert z['verified']=={'upper':upper}
            else:
                g,es,origin,_,_=data;assert E.verify(len(g),es,c)==z['verified']
                if origin:
                    t,p=origin;w=frozenset(x for i,x in enumerate(g) if c['witness']['mask']>>i&1)
                    assert T.fast(t.args[-1])(dict(p,**{t.args[0].args[0]:w}))
            for d in z['stats']['decisions']:
                key=(lambda r:L.key_for(keys,r)) if arm=='learned' else C.literal_score
                assert min(d['rows'],key=key)[0]==d['chosen'];choices+=1
                if arm=='learned':assert d['policy']==name['name']
            assert z['paid']<=PROTOCOL['work_cap'];trials+=1
    print(f'Replayed {trials} independent certificate results; {choices} recorded choices; {len(pairs)} training preferences; {len(grammar)} candidate expressions')
if __name__=='__main__':main()
