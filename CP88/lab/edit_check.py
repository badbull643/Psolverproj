"""Independent execution and post-freeze tests of serialized generator and leader."""
from self_edit import *
from pathlib import Path
import json
from distinguish_growth import interpret
from growth_check import panels4
from verdicts import associative,allsets,judge
from concept import evaluate

def read(path):
    return json.loads(Path(__file__).with_name(path).read_text())

def verify_edits():
    a=Arena()
    c1=load_c1(a)
    seed=start(a,c1)
    g=a.unpack(read('edited_generator.json'))
    summary=read('edit_trace.json')['breadth']['winner']
    current=seed
    for operation in summary['edits']:
        current=next(new for act,new in edits(a,current) if json.loads(json.dumps(act))==operation)
    insist(current is g)
    leader,=summary['leaders']
    law=make(a,leader)
    # Replay each request. A global error reduction may leave the example unsplit.
    trace=read('requests_edit.json')
    insist(trace[-1]['program']==raw(g))
    replay=[]
    for i,r in enumerate(trace):
        b,p,q=a.unpack(r['request']).args
        p,q=map(a.value,(p,q))
        def correct(t):
            return all(not evaluate(c1,c) or judge(c) for c in allsets(t))
        insist(correct(p) and not correct(q))
        def separates(generator):
            return any(interpret(e,p)!=interpret(e,q) for e in
                       {canonical(a,x,y) for x,y in combinations(expand(a,generator,2),2)})
        insist(not separates(b))
        replay.append([separates(a.unpack(row['request']).args[0]) for row in trace[i+1:]])
    print('request pair separated by later stages',replay)
    tests=[]
    for r in read('blindspots.json'):
        x,y=r['good'],r['bad']
        tests.append([interpret(law,x),interpret(law,y)])
    print('obstructions, selected law',tests)
    # All finite terms through size 3, independent counts for 3 variables.
    layers=[len(expand(a,g,n)) for n in range(5)]
    insist(layers==[3,12,66,471,3873])
    print('terms by budget',layers)
    frozen=expand(a,seed,4)
    insist(len(frozen)==6)
    # Separate task: seek a universal nontrivial return to x on modular addition.
    # Use the full generator, then test single-variable terms only.
    from verdicts import cyclic
    outputs=[]
    terms=expand(a,g,4)
    for n in (3,4):
        f=cyclic(n)
        def first(bank):
            for t in bank:
                if t.kind=='atom' or any(v.kind=='atom' and v.atom!='x' for _,v in sites(t)):continue
                b=a.call('A',a.atom('x'),a.call('=',a.atom('x'),t))
                if interpret(b,f):return raw(t)
        t=first(terms)
        insist(t and not first(frozen))
        outputs.append([n,t])
    print('new task',outputs)
    # Previous validation panel. No novel information from refitting.
    seen=set()
    positive=covered=checks=0
    for label,t in panels4():
        if t in seen:continue
        seen.add(t)
        applies=interpret(law,t)
        insist(applies==associative(t))
        if applies:
            covered+=1
            for c in allsets(t):
                if evaluate(c1,c):
                    checks+=1
                    insist(judge(c))
    print(len(seen),covered,checks)
    safe=selected=0
    for t in small():
        applies=interpret(law,t)
        insist(applies==associative(t))
        selected+=int(applies)
        good=all(not evaluate(c1,c) or judge(c) for c in allsets(t))
        safe+=int(good)
        insist(not applies or good)
    print('training verified',selected,safe)
    save('edit_validation.json',dict(requests=replay,pairs=tests,layers=layers,returns=outputs,
                                     tables=len(seen),covered=covered,checks=checks,safe=safe,selected=selected))
if __name__=='__main__':verify_edits()
