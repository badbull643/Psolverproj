"""Close the queue after lifting and audit every archived forecast."""
from cp85_long import read,tasks,prefix,Research,forecast,dump
from cp85_run import continue_search
from verify_cp85 import check


def verify():
    archive=tasks()
    s=Research.load(read('final'))
    before=Research.load(read('lift')['full']['state'])
    check(s.bank[:len(before.bank)]==before.bank)
    check(s.events[:len(before.events)]==before.events)
    parents=[]
    correct=set()
    for data,_,v,_,_,job in s.events:
        if not job: continue
        check(v==len(parents) and data not in correct)
        seq=forecast(s.bank[v],parents,81)
        check(seq==prefix(archive[data],81))
        parents.append(seq)
        correct.add(data)
    pending={r[0] for r in s.pending}
    check(len(s.bank)==len(correct))
    check(not correct & pending and correct|pending==set(archive))
    print(len(correct),'verified through index 80,',len(pending),'open')
    print('open',[archive[r[0]][1] for r in s.pending])


if __name__=='__main__':
    state=Research.load(read('lift')['full']['state'])
    continue_search(state,30000,None)
    dump('final',state.save())
    verify()
