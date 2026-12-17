"""No oracle access. Frozen solver-only comparison, train once, fork at test."""
import argparse,json,copy
from pathlib import Path
from psolve import universal_discovery as U
CAPS=(12000,120000)
TRAIN_CAP=120000
def clone(b):
    z=U.Book();z.defs=copy.deepcopy(b.defs);z.observations=b.observations.copy();return z
def run(tasks):
    book=U.Book();train=[];results=[]
    for q in tasks:
        if q['role']!='train':continue
        r=U.run(q['mission'],book,TRAIN_CAP,q['id']);train.append(r)
        print('train',q['id'],r['status'],r['paid'],r['new_definitions'],flush=True)
    snapshot=book.snapshot()
    for cap in CAPS:
        for q in tasks:
            if q['role']!='test':continue
            for mode,b in [('cold',U.Book()),('experienced',clone(book))]:
                r=U.run(q['mission'],b,cap,q['id']);r.update(cap=cap,mode=mode);results.append(r)
                print(mode,cap,q['id'],r['status'],r['paid'],r['partial_edges'],r['new_definitions'],flush=True)
    return dict(training=train,training_book=snapshot,results=results)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    out=run(json.loads(Path(a.input).read_text()));Path(a.output).write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n')
