"""Main cumulative comparison plus isolation of collection-method acquisition.
Isolated test forks are never fed back into training."""
import json,argparse,copy
from pathlib import Path
from psolve import collection_discovery as CD,adaptive_collection as AC
CAPS=(45000,500000);METHOD_CAPS=(12000,100000);TRAIN=500000
def seeded(prior,history,arm):
    b=AC.import_book(copy.deepcopy(prior)) if arm=='CP69' else CD.import_book(copy.deepcopy(prior))
    if arm=='CP69':b.lane_wins.update(history)
    return b
def without_methods(b):
    x=copy.deepcopy(b.snapshot());x['rd']['definitions']={k:d for k,d in x['rd']['definitions'].items() if d['kind']!='method'}
    x['rd']['stats']=[r for r in x['rd']['stats'] if r[0] in x['rd']['definitions']]
    removed=set(x['methods']);x['methods']={};x['utility']=[r for r in x['utility'] if r[0] not in removed]
    return AC.import_book(x)
def run(tasks,prior,history,arm):
    results=[];training=[];isotrain=[];isoresults=[]
    solve=AC.run if arm=='CP69' else CD.run
    importer=AC.import_book if arm=='CP69' else CD.import_book
    b=seeded(prior,history,arm)
    def episode(q,z,cap,mode,**kw):
        r=solve(q['mission'],z,cap,q['id'],**kw);r.update(cap=cap,mode=mode)
        print(arm,mode,q['id'],cap,r['status'],r['paid'],r.get('winner',{}).get('lane'),r.get('new_methods',0),flush=True)
        return r
    for q in tasks:
        if q['role']=='train':training.append(episode(q,b,TRAIN,'train'))
    trained=copy.deepcopy(b.snapshot())
    for cap in CAPS:
        for q in tasks:
            if q['role']!='test':continue
            for mode,z in [('seed_only',seeded(prior,history,arm)),('experienced',importer(copy.deepcopy(trained)))]:
                results.append(episode(q,z,cap,mode))
    out=dict(results=results,training=training,training_book=trained)
    if arm=='CP69':
        initial=without_methods(seeded(prior,{},arm));initial.utility.clear();initial.lane_wins.clear()
        seed=copy.deepcopy(initial.snapshot());b=initial
        for q in tasks:
            if q['role']=='method_train':isotrain.append(episode(q,b,TRAIN,'method_train',collection_only=True))
        iso=copy.deepcopy(b.snapshot())
        for cap in METHOD_CAPS:
            for q in tasks:
                if q['role']!='method_test':continue
                for mode,z in [('method_seed_only',AC.import_book(copy.deepcopy(seed))),('method_experienced',AC.import_book(copy.deepcopy(iso))),('methods_removed',without_methods(AC.import_book(copy.deepcopy(iso))))]:
                    isoresults.append(episode(q,z,cap,mode,collection_only=True))
        out.update(method_training=isotrain,method_results=isoresults,method_training_book=iso,method_initial_book=seed)
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--prior',required=True);p.add_argument('--history',required=True);p.add_argument('--output',required=True);p.add_argument('--arm',choices=('CP68','CP69'),required=True);a=p.parse_args()
    r=run(json.loads(Path(a.input).read_text()),json.loads(Path(a.prior).read_text()),json.loads(Path(a.history).read_text()),a.arm);Path(a.output).write_text(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
