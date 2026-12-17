"""Run exact frozen CP65 Discovery with the same per-task paid caps.
Separate arenas and inherited catalogue, no answer/oracle input.
This compact harness exports certificates, outcome/ledger and event hash;
different from the old full worker trace/curriculum overhead.
"""
import argparse,copy,json,time,hashlib
from pathlib import Path
from psolve import discovery as D,base_engine as B,scoped_proof as C,worker as W,construction_learning as CL
from psolve.structural_runtime import RuntimeArena
from psolve.residual_unified import Meter,Stop
from psolve.program_kernel import Invalid
CAPS=(12000,120000);TRAIN_CAP=120000
def run_one(q,cat,cfg,cap,train=False):
    m=Meter(cap,time.monotonic()+180);a=RuntimeArena(m);z=None;r=dict(record=q['id'],status='bounded')
    newcat=cat
    try:
        task=B.mission_task(a,q['mission'])
        z=D.Discovery(a,m,task,cfg)
        if cat is not None:z.choices.inherit(a.unpack(cat))
        z.initialize()
        while z.status=='searching':z.expand()
        if z.status=='certificate_candidate':
            C.replay(a,m,z.root_task,z.certificate)
            root=a.pack(z.root_task);proof=a.pack(z.certificate)
            r.update(status='certified',task=root,proof=proof)
            if train:
                z.acquire_root_choices()
                newcat=a.pack(z.choices.catalogue())
        else:r['status']=z.status
    except Stop as e:r['stop']=str(e)
    except Invalid as e:r.update(status='failed',error=str(e))
    r.update(paid=m.paid,ledger=dict(sorted(m.count.items())),event_count=len(z.events) if z else 0,
             event_sha256=hashlib.sha256(W.canon(z.events) if z else b'').hexdigest())
    return r,newcat
def main():
    p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--config',required=True);p.add_argument('--output',required=True);args=p.parse_args()
    tasks=json.loads(Path(args.input).read_text());cfg=json.loads(Path(args.config).read_text());cat=None;train=[];res=[]
    for q in tasks:
        if q['role']!='train':continue
        r,cat=run_one(q,cat,cfg,TRAIN_CAP,True);train.append(r);print('cp65 train',q['id'],r['status'],r['paid'],flush=True)
    for cap in CAPS:
        for q in tasks:
            if q['role']!='test':continue
            r,_=run_one(q,cat,cfg,cap);r.update(cap=cap,mode='CP65');res.append(r)
            print('cp65',cap,q['id'],r['status'],r['paid'],flush=True)
    Path(args.output).write_text(json.dumps(dict(training=train,training_catalogue=cat,results=res),sort_keys=True,separators=(',',':'))+'\n')
if __name__=='__main__':main()
