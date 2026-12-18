"""After transfer, continue one lineage with every remaining CP84 prefix."""
from cp85_experiment import prefix,Research,restore,dump,OUT
from cp85_worlds import TRAIN,HISTORY,TRANSFER
from cp85_worlds import EXTRA
from verify_cp85 import read,forecast


def tasks():
    result={}
    for t in TRAIN+HISTORY+TRANSFER+EXTRA: result.setdefault(prefix(t),t)
    return result


def main():
    s=Research.load(read(0))
    s.plan=restore(read('revision')['0']['chosen'])
    archive=tasks()
    s.add([x for x in archive if x not in {prefix(t) for t in TRAIN}])
    for step in range(600):
        if not s.step(limit=30000): break
        if step%10==0:
            print(step,len(s.bank),len(s.pending),s.cost,flush=True)
            s=Research.load(dump('progress',s.save()))
    else: raise RuntimeError('campaign did not settle')
    dump('long',s.save())
    (OUT/'progress.json').unlink(missing_ok=True)
    verify()


def verify():
    s=Research.load(read('long'))
    archive=tasks()
    parents=[]
    passed=[]
    wrong=[]
    for data,_,v,goal,cost,job in s.events:
        if not job: continue
        assert v==len(parents)
        m=s.bank[v]
        t=archive[data]
        assert forecast(m,parents,12)==data
        try: predicted=forecast(m,parents)
        except (OverflowError,ZeroDivisionError): predicted=()
        parents.append(predicted)
        (passed if predicted==prefix(t,41) else wrong).append(t[1])
    print('correct',len(passed),'wrong',wrong,'open',[archive[r[0]][1] for r in s.pending])
    assert len(passed)+len(wrong)+len(s.pending)==len(archive)


if __name__=='__main__': main()
