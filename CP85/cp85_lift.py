"""Post-plateau test of generators induced from learned expressions."""
from cp85_long import Research,read,tasks,dump,forecast,prefix
from psolve.b_lift import lift,wire,restore,induce
from verify_cp85 import check


def main():
    doc={}
    for label,flag in [('no sources',False),('full',True)]:
        s=Research.load(read('long'))
        trace=lift(s,flag)
        doc[label]=dict(state=s.save(),trace=wire(trace))
    dump('lift',doc)
    verify()


def verify():
    archive=tasks()
    start=Research.load(read('long'))
    for label,item in read('lift').items():
        s=Research.load(item['state'])
        check(s.bank[:len(start.bank)]==start.bank)
        check(s.events[:len(start.events)]==start.events)
        for j,grammar,work,found in restore(item['trace']):
            check(grammar==induce(s.bank[:j]) and 0<work<=200000)
            if found: check(found[1]==s.bank[j] and found[2] in grammar)
        parents=[]
        new=[]
        for data,_,v,_,_,job in s.events:
            if not job: continue
            check(v==len(parents))
            values=forecast(s.bank[v],parents)
            parents.append(values)
            check(values[:12]==data)
            if v>=len(start.bank):
                new.append((archive[data][1],values==prefix(archive[data],41)))
        print(label,len(parents),new,'open',[archive[r[0]][1] for r in s.pending])


if __name__=='__main__': main()
