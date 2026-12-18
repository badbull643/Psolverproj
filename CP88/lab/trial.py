from conversion import solve,check,learn,replay,rename,require,Arena
from copy import deepcopy
from random import Random
import json
from pathlib import Path

def assoc(op):
    return [[op,[op,'?i','?j'],'?k'],[op,'?i',[op,'?j','?k']]]

def problem():
    return dict(facts=[['D','a','b'],['D','b','c']],goal=['D','a','c'],
                defs=[['D','$v',['*','$u','$w']]],laws=[assoc('*')])

def variants(seed):
    rng=Random(seed)
    p=problem()
    p['defs'] += [['X','$v',['+','$u','$w']],['Y','$v',['h','$w','$u']]]
    p['facts'] += [['Y','a','t'],['X','a','c'],['D','a','t']]
    p['laws'] += [assoc('+')]
    if seed%2:
        p['defs'][0][1:]=reversed(p['defs'][0][1:])
    if seed%3==0:
        p['defs'][0][2 if seed%2==0 else 1]=['*','$w','$u']
    if seed%4 in (2,3):
        p['defs'][0][0]='inner'
        p['defs'].append(['D','inner'])
    for key in ['facts','defs','laws']:
        rng.shuffle(p[key])
    labels=list('abcDtXY*+h')+['inner']
    rng.shuffle(labels)
    return rename(p,{s:'s'+str(i) for i,s in enumerate(labels)})

def rejected(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError('accepted tampering')

def run():
    rows=[]
    def test(label,p):
        cert,cost=solve(p)
        if cert is not None:
            check(p,cert)
        rows.append(dict(label=label,input=p,certificate=cert,states=cost))
        return cert
    p=problem()
    c=test('original',p)
    require(c['proof']['witness']=={'?answer':['*','@0','@1']})
    a=Arena()
    b=learn(a,p,c)
    for i in range(24):
        q=rename(p,{s:s+str(i) for s in 'abc'})
        replay(a,b,q)
    q=deepcopy(p)
    q['goal']=['D','c','a']
    rejected(replay,a,b,q)
    for i in range(48):
        test('distraction',variants(i))
    q=problem()
    q['facts']=[['D','a','b'],['D','b','c'],['D','c','d']]
    q['goal']=['D','a','d']
    test('three links',q)
    q=problem()
    q['facts'].append(q['goal'])
    require('given' in test('direct',q))
    for key in ('defs','laws'):
        q=problem()
        q[key]=[]
        require(test('without '+key,q) is None)
    for x,y in [('b','a'),('c','b'),('c','a')]:
        q=problem()
        q['goal']=['D',x,y]
        require(test('false at 2,6,30',q) is None)
    q=problem()
    q['defs']=[['D','E'],['E','D']]
    require(test('alias cycle',q) is None)
    for k in range(4):
        bad=deepcopy(c)
        if k==0: bad['proof']['witness']['?answer']=['*','@0','@0']
        if k==1: bad['use'][1][0]=0
        if k==2: bad['route']=['X']
        if k==3: bad['proof']['steps'][0][3][2]='@0'
        rejected(check,p,bad)
    for label in dict.fromkeys(r['label'] for r in rows):
        group=[r for r in rows if r['label']==label]
        print(label,sum(r['certificate'] is not None for r in group),'/',len(group),
              'max states',max(r['states'] for r in group))
    print('24 renamed proof replays, 1 changed goal and 4 corruptions rejected')
    data=''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows)
    path=Path(__file__).with_name('conversion.jsonl')
    if path.exists():
        require(path.read_text()==data)
        print('Exact record reproduction passed')
    else:
        path.write_text(data)
if __name__=='__main__':
    run()
