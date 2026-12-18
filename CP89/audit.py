"""Regrade numeric programs and evaluate six longer-run classifiers out of family."""
from probe import *
import score
from panel import scalar
from functools import lru_cache

def audit():
    a=lab.Arena()
    rows=list(tasks())
    ts=list(tables(3))
    mask=requests(load_c1(a),ts)[0]
    ys=[[mask>>i & 1 for i in range(len(ts))],[int(not commutes(t)) for t in ts]]
    @lru_cache(None)
    def column(t):
        return [int(finite.interpret(t,f)) for f in ts]
    for d in (HERE,HERE/'longer'):
        for file in sorted(d.glob('*_*.json')):
            log=json.loads(file.read_text())
            for e in log['events']:
                ans=e['answer']
                if e['kind']=='integer':
                    def program(x):
                        return a.atom(x) if type(x)==int else a.call(x[0],*map(program,x[1:]))
                    assert e['grade']==status(None if ans is None else program(ans),rows[e['task']][2])
                if e['kind'] in ('fit','separate') and not e['parent'] and e['status']=='verified':
                    from continue_lab import task_from_json
                    assert finite.audit(a,task_from_json(a,rows[e['task']][0]),lab.make(a,ans))
                if 'predicted' not in e or file!=HERE/'longer/original_shared-both.json':continue
                p=program(ans['program'])
                xs=[column(lab.make(a,t)) for t in ans['laws']]
                truth=ys[e['block']%2]
                got=[scalar(p,x) for x in zip(*xs)]
                print('block',e['block'],'errors',sum(u!=v for u,v in zip(got,truth,strict=True)),
                      'positive labels',sum(truth),'out of',len(ts))
    score.HERE=HERE/'longer'
    for arm in ['shared-both','answers-both','reset-both']:
        print(json.dumps(score.score('original',arm)[0],sort_keys=True))

if __name__=='__main__':audit()
