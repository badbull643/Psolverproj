"""Online retention. The cache stores B programs only after full proof replay."""
from primitive import Arena,convert,verify,require,validate,open_body,search
from probe import problem
from pathlib import Path
import json

def session():
    a=Arena()
    memory=[]
    history=[]
    for i,rev in enumerate([False,False,True,True,False,True]):
        p=problem('R'+str(i),'f'+str(i),rev)
        if i>=3:
            p['facts'][0][1]=p['goal'][1]=['h','d']
        validate(p)
        routes=[]
        log=[]
        local=memory.copy()
        for s in p['facts']+[p['goal']]:
            failed=0
            for b in local:
                r,n=convert(p['laws'],s,cache=a.value(b))
                if r:
                    log.append([failed,0])
                    break
                failed+=1
            else:
                r,n=convert(p['laws'],s)
                require(r is not None)
                local.append(a.datum(r['code']))
                log.append([failed,n])
            routes.append(r)
        eq=[open_body(r['out'],'@'+str(k)) for k,r in enumerate(routes[:-1])]
        start,target=open_body(routes[-1]['out'],'?answer')
        proof=search(dict(start=start,goal=target,rules=eq+p['eq']),'fair',64)
        cert=dict(routes=routes,proof=proof)
        verify(p,cert)
        memory=local
        history.append(dict(problem=p,certificate=cert,attempts=log,stored=len(memory)))
    require([sum(n for f,n in row['attempts']) for row in history]==[63,0,55,0,0,0])
    print([row['attempts'] for row in history])
    path=Path(__file__).with_name('retention.json')
    data=json.dumps(history,sort_keys=True,indent=2)+'\n'
    if path.exists():
        require(path.read_text()==data)
    else:
        path.write_text(data)
if __name__=='__main__':
    session()
