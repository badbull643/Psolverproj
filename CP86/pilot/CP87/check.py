import json,sys
from collections import defaultdict
from run import CAP
from core import audit,size
def check(path):
    counts=defaultdict(list)
    training=set()
    exams=set()
    seen=set()
    verified=0
    for rec in map(json.loads,open(path)):
        arm=rec['arm']
        gen=rec['gen']
        n=rec.get('n',3)
        key=rec['seed'],gen,n,arm
        assert key not in seen
        seen.add(key)
        for trial in rec.get('trials',[rec]):
            rows=trial['rows']
            assert len(set(r[0] for r in rows))==(16 if arm=='training' else 64)
            assert trial['cost']==sum(r[2] for r in rows)
            assert trial['wins']==sum(r[1] is not None for r in rows)
            for target,t,c in rows:
                assert 0<=c<=CAP
                (training if arm=='training' else exams).add((n,target))
                if t is not None:
                    assert audit(t,n)==target
                    verified+=1
        if arm=='training':
            assert rec['chosen']==max(rec['trials'],key=lambda u:(u['wins'],-u['cost']))['p']
            counts[n,gen,arm].append(sum(t['cost'] for t in rec['trials']))
        else:
            if arm not in ('knowledge','both'): assert not rec['library']
            counts[n,gen,arm].append(rec['wins'])
    assert len(seen)==195 and len(training)==48 and len(exams)==128 and not training&exams
    print('Verified successes including repeats',verified)
    for k,v in sorted(counts.items()): print(*k,v,sum(v))
if __name__=='__main__': check(sys.argv[1])
