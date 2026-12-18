"""No score feedback on the final evaluation set."""
import json
from campaign import Campaign, ARMS
from panel import datasets, status, task

CAP=1600


def evaluate(snapshot,rows,arm):
    c=Campaign.load(snapshot)
    results=[]
    for row in rows:
        s=c.solve(task(c.a,row),CAP,arm)
        witness=s.first_witness
        results.append(dict(family=row[0],name=row[1],work=s.spent,counts=dict(s.count),
            status=status(s.answer,row),program=c.a.pack(s.answer) if s.answer else None,
            witness=c.a.pack(witness) if witness else None))
    return results


def score(rows):
    return sum(r['status']=='ok' for r in rows),-sum(r['work'] for r in rows)


def experiment():
    fit,dev,test=datasets()
    seen=set()
    excluded=[]
    for rows in (fit,dev,test):
        for r in rows[:]:

            key=tuple(r[2]),tuple(r[3])
            if key in seen:
                excluded.append(r[1])
                rows.remove(r)
                continue
            seen.add(key)
    c=Campaign()
    c.train([task(c.a,row) for row in fit],CAP)
    snapshot=json.loads(json.dumps(c.save()))
    validation={arm:evaluate(snapshot,dev,arm) for arm in ARMS}
    c.selected=max(ARMS,key=lambda arm:score(validation[arm]))
    frozen=c.save()
    exam={arm:evaluate(frozen,test,arm) for arm in ARMS}
    return dict(cap=CAP,excluded=excluded,state=frozen,selected=c.selected,validation=validation,exam=exam)


if __name__=='__main__':
    print(json.dumps(experiment(),separators=(',',':')))
