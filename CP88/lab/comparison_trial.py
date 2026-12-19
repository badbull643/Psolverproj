from compare_b import Arena,compare,interface,solve,require,make,permutations,inline
from blind import search_panel
from probe import problem
from pathlib import Path
from copy import deepcopy
import json

def chain(n):
    p=problem()
    pts=list('abcdefghijk')
    p.update(facts=[['D',x,y] for x,y in zip(pts[:n],pts[1:])],goal=['D','a',pts[n]])
    return p

def tests():
    a=Arena()
    p=problem()
    q=problem('R')
    q.update(facts=[['R','u','v'],['R','v','w']],goal=['R','u','w'])
    t=search_panel(p)
    u=search_panel(q,saved=[t['program']])
    require(u['program']==t['program'])
    program=a.value(a.datum(t['program']))
    report=compare(a,interface(a,p),interface(a,q))
    require(a.value(report.args[-1])==())
    require(a.unpack(a.pack(report)) is report)
    def diff(l,r):
        return compare(a,make(a,l),make(a,r))
    clash=diff(['f','x','x'],['f','x','y'])
    require(a.value(clash.args[-1]))
    require(a.value(diff(['f','a','b'],['f','z','z']).args[-1]))
    require(len(diff(['f','x'],['f','x','y']).args[3].children)==1)
    require(len(compare(a,report,clash).args[3].children)>0)
    require(not compare(a,report,report).args[3].children)
    # Compare B data of different primitive types, requests and entire scripts.
    require(compare(a,a.atom(True),a.atom(1)).args[3].children)
    require(compare(a,a.datum(p),a.datum(q)).args[3].children)
    require(compare(a,a.datum(program),a.datum(t['program'])).args[3].children==())
    rows=[dict(training=[p,q],cold=t,replay=u,report=a.pack(report))]
    for n in range(2,6):
        cases=[]
        for ordering in permutations(range(n)):
            task=chain(n)
            task['facts']=[task['facts'][i] for i in ordering]
            raw,rank=[solve(a,report,program,task,b) for b in (False,True)]
            require(rank['proof'] is not None)
            row=dict(n=n,order=ordering,input=task,plain=raw,ranked=rank)
            rows.append(row)
            cases.append(row)
        for mode in ('plain','ranked'):
            panel=[r[mode] for r in cases]
            print(n,mode,len(panel),sum(z['proof'] is not None for z in panel),
                  *(sum(z[k] for z in panel) for k in ('checks','scored','visits','subtrees')))
    def extra(label,task,expected):
        record=solve(a,report,program,task,True)
        require(bool(record['proof'])==expected)
        print(label,record['checks'],expected)
        rows.append(dict(label=label,input=task,result=record))
    task=chain(3)
    task['facts'].insert(1,['D','x','y'])
    extra('distractor',task,True)
    task=chain(3)
    task['goal']=['D','d','a']
    extra('reverse goal',task,False)
    task=chain(3)
    task['facts'][1][1]='x'
    extra('broken link',task,False)
    task=chain(3)
    task['laws'][0][1:]=reversed(task['laws'][0][1:])
    extra('reverse definition',task,False)
    task=chain(3)
    term=['*','?x','?y']
    task['eq']=[[term,term]]
    extra('same interface without associativity',task,False)
    task=chain(3)
    task['facts'][0][1]=task['goal'][1]=['g','x']
    extra('nested object',task,True)
    file=Path(__file__).with_name('comparison.jsonl')
    data=''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows)
    if file.exists():
        require(file.read_text()==data)
    else:
        file.write_text(data)
if __name__=='__main__':
    tests()
