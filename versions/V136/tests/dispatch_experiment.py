"""Frozen V132 paired agenda controls, resource-aware activation, stress test."""
import json,hashlib,time
from pathlib import Path
from dataclasses import replace
from psolve import agenda as A,agenda_curriculum as C,curriculum as U,definitions as D,procedures as V,terms as T,reasoning as R,synthesis as Y,proofopt as P
from test_agenda import case,grammar
from test_planning import ctx
ROOT=Path('runs/v132_development')
FIXTURE=Path('tests/fixtures/v132_context_dispatch.json')

def pair(t,g,limits,available=None):
    rows=[]
    for enabled in (False,True):
        active=replace(g,context_dispatch=enabled)
        d=A.descriptor(t.context,(t.target,),active,limits,available)
        start=time.perf_counter();r=A.select(d);elapsed=time.perf_counter()-start
        A.verify_report(d,r)
        rows.append(dict(descriptor=d,report=r,seconds=elapsed))
    return dict(task=t.to_data(),modes=rows)

def stress_defs(count):
    a,b=map(D.hole,range(2));p=V.Procedure(1,(('unname',(0,),(),0),),(1,))
    labels=(None,)+tuple('unrelated_'+str(i) for i in range(count))
    return tuple(D.GuardedDefinition.create(D.certify(D.Contract((D.named(0,a<=b) if label is None else T.named(label,a<=b),),(a<=b,)),p)) for label in labels)

def stress_tasks(count):
    a,b,c=map(T.var,('stressA','stressB','stressC'))
    return (U.Task('stress_positive_'+str(count),ctx((T.named('fresh',a<=b),T.named('other',b<=c)),(a<=b,)),a<=b),
            U.Task('stress_negative_'+str(count),ctx((T.named('fresh',a<=b),T.named('other',b<=c)),(a<=c,)),a<=c,False))

def main():
    f=json.loads(FIXTURE.read_text());digest=hashlib.sha256(FIXTURE.read_bytes()).hexdigest()
    assert digest==(ROOT/'evaluation_freeze.txt').read_text().split()[0]
    limits=A.Limits(**f['limits']);source=json.loads(Path(f['curriculum_source']).read_text())
    out=dict(fixture_sha256=digest,rounds=[],controls=[],stress=[])
    for i,row in enumerate(source['rounds']):
        r=row['round'];U.verify_round(r)
        g=Y.Grammar.from_data(r['grammar']);defs=tuple(D.GuardedDefinition.from_data(c['definition']) for c in r['mining']['candidates'])
        tasks=tuple(U.Task.from_data(t) for t in r['validation']);new=D.Library.from_data(r['promoted']).definitions
        d=C.descriptor(replace(g,context_dispatch=True),defs,tasks,limits)
        report=C.select(d);C.verify(d,report)
        selected=tuple(defs[j] for j in report['selected']['indices']) if report['selected'] else ()
        print('portfolio',i+1,report['status'],len(report['records']),'selected',len(selected),report['selected']['metrics'] if report['selected'] else None,flush=True)
        # Only after selection do we access transfer tasks.
        fresh=tuple(U.Task.from_data(t) for t in row['transfer']['tasks'])
        U.partitions(tuple(U.Task.from_data(t) for t in r['train']),tasks,fresh)
        transfer=[dict(name=t.name,baseline=pair(t,g,limits),learned=pair(t,U.with_definitions(g,new),limits),
                       agenda_selected=C.evaluate(t,U.with_definitions(replace(g,context_dispatch=True),selected),limits)) for t in fresh]
        out['rounds'].append(dict(round=i+1,portfolio_descriptor=d,portfolio=report,agenda_selected=D.Library(selected).to_data(),
                                 forward_selected=D.Library(new).to_data(),transfer=transfer))
        print('transfer',i+1,[(x['name'],x['learned']['modes'][0]['report']['stats']['trials'],x['learned']['modes'][1]['report']['stats']['trials']) for x in transfer],flush=True)
        (ROOT/'dispatch_experiment.json').write_text(json.dumps(out,separators=(',',':')))
    for n in f['agenda_controls']:
        c,ts,g=case(n);lim=A.Limits(trials=1) if n=='budget' else limits
        modes=[]
        for enabled in (False,True):
            d=A.descriptor(c,ts,replace(g,context_dispatch=enabled),lim);r=A.select(d);A.verify_report(d,r);modes.append(dict(descriptor=d,report=r))
        out['controls'].append(dict(name=n,modes=modes))
    for n in f['stress']['definition_counts']:
        g=grammar(stress_defs(n),rules=())
        for t in stress_tasks(n):out['stress'].append(dict(distractors=n,**pair(t,g,limits)))
    (ROOT/'dispatch_experiment.json').write_text(json.dumps(out,separators=(',',':')))
    # Export agenda-specific additions separately. Retain all previous
    # certified definitions for forward synthesis; don't overwrite libraries.
    lib=D.Library(tuple({q.name:q for row in out['rounds'] for q in D.Library.from_data(row['agenda_selected']).definitions}.values()))
    (ROOT/'agenda_selected_additions.json').write_text(json.dumps(lib.to_data(),indent=2))
    print('complete',len(out['controls']),len(out['stress']),flush=True)
if __name__=='__main__':main()
