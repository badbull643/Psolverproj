"""Each evaluation is an isolated book. The task labels/oracle are not read."""
import json,argparse,copy
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from itertools import repeat
from psolve import hypersection_discovery as H
TRAIN=1500000;CAPS=(120000,2000000)
CROSS_IDS=('test-09','test-10','test-11','test-17')
def eval_one(z):
    q,prior,trained,cap,mode=z
    if mode=='seed_only':b=H.Book(copy.deepcopy(prior))
    else:
        b=H.import_book(copy.deepcopy(trained))
        if mode=='cross_removed':
            gone=set(b.crosses);b.crosses={};b.stats=type(b.stats)({k:v for k,v in b.stats.items() if k[0] not in gone})
    r=H.run(q['mission'],b,cap,q['id'],cross=mode!='cross_disabled');r.update(mode=mode,cap=cap)
    return r
def run(tasks,prior,workers=2):
    b=H.Book(copy.deepcopy(prior));training=[]
    for q in tasks:
        if q['role']=='train':
            r=H.run(q['mission'],b,TRAIN,q['id']);r.update(mode='train',cap=TRAIN);training.append(r)
            print('train',q['id'],r['status'],r['paid'],r['new_sections'],r['new_crosses'],flush=True)
    trained=copy.deepcopy(b.snapshot());jobs=[]
    for cap in CAPS:
        for q in tasks:
            if q['role']!='test':continue
            for mode in ('seed_only','experienced',*(('cross_removed','cross_disabled') if q['id'] in CROSS_IDS else ())):
                jobs.append((q,prior,trained,cap,mode))
    results=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for r in pool.map(eval_one,jobs):
            results.append(r);print(r['mode'],r['record'],r['cap'],r['status'],r['paid'],r['new_sections'],r['new_crosses'],r.get('winner',{}).get('inherited_sections'),r.get('winner',{}).get('inherited_crosses'),flush=True)
    return dict(training=training,training_book=trained,results=results)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--prior',required=True);p.add_argument('--output',required=True);p.add_argument('--workers',type=int,default=2);a=p.parse_args()
    r=run(json.loads(Path(a.input).read_text()),json.loads(Path(a.prior).read_text()),a.workers);Path(a.output).write_text(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
