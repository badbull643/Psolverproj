"""Cumulative experiment: every arm starts with the same audited CP67 prior.
Fresh evaluation from identical trained checkpoints, no cross-test updates.
"""
import json,argparse,copy
from pathlib import Path
from psolve import collection_discovery as C, relational_discovery as D
CAPS=(45000,500000);TRAIN=500000
def rdclone(b):return C.import_rd(copy.deepcopy(b.snapshot()))
def clone(b,transforms=True):
    x=copy.deepcopy(b.snapshot())
    if not transforms:x['definitions']={};x['stats']=[]
    return C.import_book(x)
def run(tasks,prior,arm):
    res=[];tr=[]
    if arm=='CP67':b=C.import_rd(prior);solve=D.run
    else:b=C.Book();b.rd=C.import_rd(prior);solve=C.run
    for q in tasks:
        if q['role']!='train':continue
        r=solve(q['mission'],b,TRAIN,q['id']);tr.append(r)
        print(arm,'train',q['id'],r['status'],r['paid'],r.get('winner',{}).get('lane'),r.get('new_transformers',0),flush=True)
    trained=b.snapshot()
    for cap in CAPS:
        for q in tasks:
            if q['role']!='test':continue
            if arm=='CP67':modes=[('CP67',rdclone(b))]
            else:
                z=C.Book();z.rd=C.import_rd(prior)
                modes=[('seed_only',z),('experienced',clone(b))]
                if cap==CAPS[0]:modes.append(('transformers_removed',clone(b,False)))
            for mode,z in modes:
                r=solve(q['mission'],z,cap,q['id']);r.update(cap=cap,mode=mode);res.append(r)
                print(mode,cap,q['id'],r['status'],r['paid'],r.get('winner',{}).get('lane'),r.get('winner',{}).get('inherited'),flush=True)
    return dict(training=tr,training_book=trained,results=res)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--prior',required=True);p.add_argument('--output',required=True);p.add_argument('--arm',choices=('CP67','CP68'),required=True);a=p.parse_args()
    r=run(json.loads(Path(a.input).read_text()),json.loads(Path(a.prior).read_text()),a.arm);Path(a.output).write_text(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
