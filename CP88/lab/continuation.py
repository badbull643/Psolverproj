from campaign_trial import *

def readfile(name):
    return json.loads(Path(__file__).with_name(name).read_text())

def order_tasks(a,order):
    tasks=list(a.unpack(readfile('campaign_tasks.json')['stream']).args)
    if order=='reverse':tasks.reverse()
    if order=='shuffle':Random(801).shuffle(tasks)
    return tasks

def retry(s):
    a=s.a
    active=deque()
    spent=0
    hit=[]
    for ev in s.events:
        t,tests,_,ans,_=ev.args
        spent+=len(tests.args)
        if ans is a.atom(None):active.append(t)
        else:hit.append(spent)
    before=spent
    logs=[]
    work=Counter()
    while active and spent<9600:
        t=active.popleft()
        s.todo.append(t)
        result=s.step(True,min(LIMIT,9600-spent))
        _,tests,_,ans,m=result.args
        spent+=len(tests.args)
        row=a.value(m)
        work.update(row)
        if ans is not a.atom(None):
            insist(audit(a,t,ans))
            hit.append(spent)
        elif len(tests.args)==LIMIT:active.append(t)
        logs.append(dict(task=next(i for i,e in enumerate(s.events) if e.args[0] is t),
                         cumulative=spent,stats=row,answer=raw(ans)))
    counts={str(b):sum(i<=b for i in hit) for b in (5400,6400,9600)}
    return dict(initial_spent=before,total=spent,counts=counts,logs=logs,overhead=dict(work))

def main():
    results={}
    old=readfile('campaign_results.json')
    for order in ('original','reverse','shuffle'):
        results[order]={}
        for mode in ARMS:
            a=Arena()
            s=Session(a,mode,order_tasks(a,order))
            while s.todo:s.step()
            insist(report(s)==old[order][mode])
            out=retry(s)
            print(order,mode,out['counts'],out['total'],flush=True)
            results[order][mode]=out
    save('continuation.json',results)
if __name__=='__main__':main()
