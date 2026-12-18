"""Frozen mixed campaign. Run from any directory."""
import sys,json,random,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from psolver import Workspace,lab
from continuation import order_tasks
from editor_test import commutes
from reuse_test import samples
from grow import load_c1,requests
from followup import panel
from panel import status

ARMS=['shared-both','reset-both','answers-both','parts-both','isolated-both',
      'shared-fifo','shared-shared','shared-rules','shared-policy']
ORDERS=['original','reverse','shuffle']

def panels():
    a=lab.Arena()
    for i in range(6):
        ts=samples(5+i//2,89103+i)['minimum']
        random.Random(89501+i).shuffle(ts)
        if i%2:
            y=[int(not commutes(f)) for f in ts]
        else:
            m=requests(load_c1(a),ts)[0]
            y=[m>>j & 1 for j in range(len(ts))]
        k=len(ts)*2//3
        yield dict(kind='panel',tables=ts[:k],labels=y[:k]),ts[k:],y[k:]

def tasks():
    a=lab.Arena()
    for t,r in zip(order_tasks(a,'original'),panel(),strict=True):
        f,v=map(a.value,t.args)
        yield (dict(kind=t.op,table=f,**{'other' if t.op=='separate' else 'outputs':v}),
               dict(kind='integer',inputs=r[2],outputs=r[3]),r)

def run(arm,order):
    w=Workspace(*arm.split('-'))
    rows=list(tasks())
    ids=list(range(len(rows)))
    if order=='reverse':ids.reverse()
    if order=='shuffle':random.Random(801).shuffle(ids)
    out=[]
    index={}
    def drain(block):
        while w.queue:
            e=w.step()
            e['block']=block
            ix=e['task']=index[e['parent'] or e['id']]
            if e['kind']=='integer':
                r=rows[ix][2]
                p=w.journal[-1].args[-1].args[-1]
                e.update(family=r[0],grade=status(None if e['status']=='miss' else p,r))
            out.append(e)
    for b,(p,hidden,y) in enumerate(panels()):
        j=w.enqueue(p)
        index[j]='panel'+str(b)
        drain(b)
        last=out[-1]
        assert last['id']==j
        maj=int(2*sum(p['labels'])>len(p['labels']))
        last.update(majority=maj,baseline=y.count(maj),held=y)
        if last['status']=='verified':
            last['predicted']=list(w.predict(j,hidden))
        for ix in ids[20*b:20*b+20]:
            for job in rows[ix][:2]:
                index[w.enqueue(job)]=ix
        drain(b)
        print(arm,order,b,len(out),flush=True)
    wire=json.dumps(w.save(),separators=(',',':')).encode()
    if arm==ARMS[0] and order==ORDERS[0]:
        (HERE/'state.json').write_bytes(wire)
    report=dict(arm=arm,order=order,sha256=hashlib.sha256(wire).hexdigest(),events=out)
    (HERE/f'{order}_{arm}.json').write_text(json.dumps(report,sort_keys=True)+'\n')

if __name__=='__main__':
    if len(sys.argv)==3:run(*sys.argv[1:])
    else:
        for o in ORDERS:
            for a in ARMS:run(a,o)
