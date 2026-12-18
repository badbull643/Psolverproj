"""Offline replay. No search result can certify a new point by extrapolation."""
from cp82_experiment import (ROOT, O, U, C, L, Invalid, Counter, json, CAP,
                             load, freeze, solved)
from psolve.b_generations import ground, select, fill, Lineage
from psolve.b_relations import identity
import cp82_inquiry as I
import cp82_theory as T
import cp82_transfer as X

counts=Counter()


def frozen(prefix,module):
    f=load(prefix+'_freeze.json')
    assert f==json.loads(json.dumps(module()))
    return f,load(prefix+'_results.json')


def ledger(r):
    assert all(type(x) is int and x>=0 for x in r['ledger'].values())
    assert sum(r['ledger'].values())==r['paid']
    counts['ledgers']+=1


def point(a,m,p,row,wire):
    eq=a.call('term/eq',ground(a,m,p,row[:-1]),L.Q.const(a,row[-1]))
    C.replay(a,m,C.task(a,eq),a.unpack(wire))
    counts['point_proofs']+=1


def prediction(a,m,p,xs):
    try:
        return L.run(m,p,xs)
    except (Invalid,IndexError):
        return None


def fit(a,m,r,rows):
    ledger(r)
    assert r['paid']<=CAP
    if 'program' not in r:
        assert r['status']=='bounded'
        return None
    p=a.unpack(r['program'])
    assert len(r['proofs'])==len(rows)
    for obs,w in zip(rows,r['proofs']):
        point(a,m,p,obs,w)
    if r['edit']:
        rule,parent,value=map(a.unpack,r['edit'])
        assert fill(a,m,parent,select(a,m,rule,parent),value) is p
        counts['edits']+=1
    for e in r['rejections']:
        assert e['row'] in rows
        assert prediction(a,m,a.unpack(e['program']),e['row'][:-1])!=e['row'][-1]
        counts['counterexamples']+=1
    return p


def check(a,m,r,obs):
    assert r['name']==obs['name']
    first=r.get('first',r)
    p=fit(a,m,first,obs['train'])
    if 'challenge' in r:
        pt=r['challenge'][:-1]
        assert tuple(pt) in I.PROBES and I.ORACLES[r['name']](*pt)==r['challenge'][-1]
        assert a.value(a.unpack(r['experiment']).args[0])==tuple(pt)
        if 'repair' in r:
            assert prediction(a,m,p,pt)!=r['challenge'][-1]
            p=fit(a,m,r['repair'],[r['challenge'],*obs['train']])
            counts['repairs']+=1
        else:
            point(a,m,p,r['challenge'],r['challenge_proof'])
    if p is None:
        assert not r['predictions']
        return None
    assert len(r['predictions'])==len(obs['test'])
    for row,test in zip(obs['test'],r['predictions']):
        assert row[:-1] not in [r[:-1] for r in obs['train']]
        y=prediction(a,m,p,row[:-1])
        assert test['value']==str(y)
        assert bool(test['proof'])==(y==row[-1])
        if test['proof']:
            point(a,m,p,row,test['proof'])
    return p


def audit(panel,record,base=False):
    m=U.Meter(100000000)
    a=O.Arena(m)
    old=[]
    known={}
    logs=record[:-1] if base else record['logs']
    assert len(logs)==len(panel['waves'])
    for g,(wave,log) in enumerate(zip(panel['waves'],logs)):
        ledger(log)
        assert sorted(r['name'] for r in log['rows'])==sorted(o['name'] for o in wave)
        state=Lineage.restore(a,m,log['state'])
        assert state.snapshot()==log['state'] and state.generation==g
        assert state.models[:len(old)]==old
        old=list(state.models)
        for lesson in state.history:
            gen,before,after,op,arg=lesson.args
            assert gen.atom<=g and before in old and after in old and op in state.rules
            assert fill(a,m,before,select(a,m,op,before),arg) is after
            counts['lesson_replays']+=1
        for r in log['rows']:
            obs=next(o for o in wave if o['name']==r['name'])
            p=check(a,m,r,obs)
            if p is not None:
                known[r['name']]=(p,obs)
        if 'retention' in log:
            expected={name:p in old and all(prediction(a,m,p,z[:-1])==z[-1]
                         for z in o['test']) for name,(p,o) in known.items()}
            assert log['retention']==expected
        for wire in log.get('claims',[]):
            lhs,rhs,guards=O.need(a.unpack(wire),'theory/identity',3)
            assert rhs in old and all(x in old for x in lhs.args)
            assert identity(m,lhs,rhs)==list(a.value(guards))
            counts['conditional_identities']+=1
    refs=record[-1]['rows'] if base else record['refs']
    assert len(refs)==len(panel['refs'])
    if base:
        ledger(record[-1])
    for r,obs in zip(refs,panel['refs']):
        check(a,m,r,obs)


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    for name,fn in [('cp82',freeze),('cp82_inquiry',I.freeze),('cp82_theory',T.freeze)]:
        f,data=frozen(name,fn)
        assert len(data)==len(f['panels'])
        for panel,results in zip(f['panels'],data):
            if name=='cp82_theory':
                audit(panel,results)
            else:
                assert set(results)==set(f['arms'])
                for arm,r in results.items():
                    audit(panel,r,name=='cp82')
    f,data=frozen('cp82_transfer',X.freeze)
    assert len(data)==3
    for lineage in data:
        assert len(lineage)==6
        for g,arms in enumerate(lineage):
            assert set(arms)==set(f['arms'] if g==5 else ['full'])
            for rows in arms.values():
                m=U.Meter(10000000)
                a=O.Arena(m)
                assert len(rows)==len(f['exam'])
                for row,obs in zip(rows,f['exam']):
                    check(a,m,row,obs)
    print('PASS',dict(counts))


if __name__=='__main__':
    main()
