"""Frozen transfer tests and restartable induction runs."""
import json,random
from pathlib import Path
from psolve.b_rebuild import Research,trial,run,wire,restore
from cp85_worlds import TRAIN,EXAM

OUT=Path('evidence85')
SEEDS=(0,85,185)
CAP=3000


def prefix(t,n=12):
    return tuple(t[2](i) for i in range(n))


def judge(t,model,bank):
    if not model: return 'miss'
    try:
        return 'ok' if run(model,bank,41)==prefix(t,41) else 'wrong'
    except (OverflowError,ZeroDivisionError):
        return 'undefined'


def dump(name,obj):
    path=OUT/(name+'.json')
    path.write_text(json.dumps(obj,separators=(',',':')))
    return json.loads(path.read_text())


def exam(s,plan,cap):
    rows=[]
    for t in EXAM:
        model,cost,job=trial(prefix(t),s.bank,plan,cap)
        rows.append((t[1],judge(t,model,s.bank),cost,model,job))
    print(sum(r[1]=='ok' for r in rows),end=' ',flush=True)
    return wire(tuple(rows))


def train(seed):
    tasks=list(TRAIN)
    if seed: random.Random(seed).shuffle(tasks)
    s=Research()
    s.add(map(prefix,tasks))
    snapshots={}
    print('seed',seed,flush=True)
    for step in range(300):
        if not s.step(): break
        if len(s.events)%6==0:
            s=Research.load(dump('resume',s.save()))
        if len(s.bank) in (5,10,15,20) and str(len(s.bank)) not in snapshots:
            snapshots[str(len(s.bank))]=exam(s,s.plan,CAP)
    else: raise RuntimeError('campaign did not settle')
    s=Research.load(dump(str(seed),s.save()))
    print('fit',len(s.bank),'events',len(s.events),'repairs',len(s.repairs),'cost',s.cost,flush=True)
    base=Research().plan
    controls={
      'learned':s.plan,
      'generated only':('chain',*(p for p in s.plan[1:] if p[0] not in ('generate','copy'))),
      'no bootstrap':('chain',*(p for p in s.plan[1:] if p[0]!='generate')),
      'copy first':('chain',*(p for p in s.plan[1:] if p[0]=='copy'),*base[1:]),
      'original':base}
    results={k:exam(s,p,CAP) for k,p in controls.items()}
    results['learned4']=exam(s,s.plan,CAP*4)
    print(flush=True)
    return dict(marks=snapshots,tests=results)


def main():
    OUT.mkdir(exist_ok=True)
    empty=Research()
    cold={str(n):exam(empty,empty.plan,n) for n in (CAP,CAP*4,90000)}
    results={seed:train(seed) for seed in SEEDS}
    dump('report',dict(cold=cold,runs=results))
    (OUT/'resume.json').unlink(missing_ok=True)


if __name__=='__main__': main()
