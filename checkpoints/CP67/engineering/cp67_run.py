"""Frozen fresh experiment, only input passed; held-out books fork training."""
import argparse,json,copy
from pathlib import Path
from psolve import relational_discovery as D, universal_discovery as U
CAPS=(30000,400000);TRAIN=400000
def legacyclone(b):
    z=U.Book();z.defs=copy.deepcopy(b.defs);z.observations=b.observations.copy();return z
def clone(b,methods=True):
    z=D.Book();z.defs=copy.deepcopy({k:d for k,d in b.defs.items() if methods or d['kind']!='method'})
    z.stats=b.stats.copy();z.legacy=legacyclone(b.legacy);return z
def run(tasks,arm):
    tr=[];res=[]
    b=D.Book() if arm=='CP67' else U.Book()
    solve=D.run if arm=='CP67' else U.run
    for q in tasks:
        if q['role']!='train':continue
        r=solve(q['mission'],b,TRAIN,q['id']);tr.append(r)
        print(arm,'train',q['id'],r['status'],r['paid'],r.get('winner',{}).get('lane'),r['new_definitions'],flush=True)
    book=b.snapshot()
    for cap in CAPS:
        for q in tasks:
            if q['role']!='test':continue
            if arm=='CP67':
                modes=[('cold',D.Book()),('experienced',clone(b))]
                if cap==CAPS[0]:modes.append(('methods_removed',clone(b,False)))
            else:modes=[('CP66',legacyclone(b))]
            for mode,z in modes:
                r=solve(q['mission'],z,cap,q['id']);r.update(cap=cap,mode=mode);res.append(r)
                print(mode,cap,q['id'],r['status'],r['paid'],r.get('winner',{}).get('lane'),r.get('winner',{}).get('inherited'),flush=True)
    return dict(training=tr,training_book=book,results=res)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--output',required=True);p.add_argument('--arm',choices=('CP66','CP67'),required=True);a=p.parse_args()
    r=run(json.loads(Path(a.input).read_text()),a.arm);Path(a.output).write_text(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
