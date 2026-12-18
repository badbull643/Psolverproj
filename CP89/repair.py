"""Post hoc single-example challenge. Keep the engine and original data fixed."""
from probe import *

def main():
    test=list(tables(3))
    truth=[int(not commutes(t)) for t in test]
    history=json.loads((HERE/'state.json').read_text())
    out=[]
    for b,(p,_,_) in enumerate(panels()):
        if b not in (3,5):continue
        n=len(p['tables'][0])
        right=tuple(tuple(range(n)) for _ in range(n))
        assert right not in p['tables'] and commutes(right)
        for extra in (False,True):
            w=Workspace.restore(history)
            data=dict(p,tables=p['tables']+[right]*int(extra),labels=p['labels']+[0]*int(extra))
            j=w.enqueue(data)
            events=[]
            while w.queue:events.append(w.step())
            r=dict(block=b,extra=extra,events=events)
            if events[-1]['status']=='verified':
                r['errors']=sum(x!=y for x,y in zip(w.predict(j,test),truth,strict=True))
            out.append(r)
    print(json.dumps(out,sort_keys=True))

if __name__=='__main__':main()
