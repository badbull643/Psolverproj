"""Independent finite checker; checks every best program and training promotion.
No independent replay of all candidate generation, nor symbolic theorem claim.
"""
import json,hashlib,collections
from pathlib import Path
from psolve import open_growth as V,growth as G
from v180_replay import term,rows_of,OPS,read
from v183_replay import replay as legacy
ROOT=Path(__file__).resolve().parents[1]
def val(e,row,defs):
    tag,k,*args=e
    if tag=='arg':return row[k]
    if tag=='const':return G.decode_data(args[0])
    v=tuple(val(a,row,defs) for a in args)
    if tag=='call':return val(defs[k]['body'],v,defs)
    assert tag=='op'
    return OPS[k](*v)
def independent_loss(x,obs):
    a,b,c=obs
    return sum(bool((aa and not ll) or ((ll or bb) and not cc)) for aa,bb,cc,ll in zip(a,b,c,x))+int(not any(ll and cc and not aa for aa,cc,ll in zip(a,c,x)))+int(not any(cc and not aa and not ll for aa,cc,ll in zip(a,c,x)))
def check(task,rec,cat):
    rows=rows_of(task);n=len(rows);types=tuple(x['type'] for x in task['inputs'])
    obs=tuple(tuple(term(task[k],{'x'+str(i):v for i,v in enumerate(row)}) for row in rows) for k in ('antecedent','alternative','conclusion'))
    a,b,c=obs
    possible=all(not (aa or bb) or cc for aa,bb,cc in zip(a,b,c)) and sum(cc and not aa for aa,cc in zip(a,c))>=2
    assert rec['task_digest']==G.digest(task) and rec['catalogue_digest']==G.digest(cat) and rec['catalogue_size']==len(cat['entries'])
    assert rec['paid']==sum(rec['counts'].values())<=rec['cap']
    defs=V.validate_catalogue(cat)
    prev=None;paid=0
    for q in rec['progress']:
        assert paid<=q['paid']<=rec['paid'];paid=q['paid']
        p=G.decode_data(q['program']);assert G.infer(p,types,defs)=='bool'
        l=independent_loss([val(p,r,defs) for r in rows],obs)
        assert q['loss']==l and (prev is None or l<prev);prev=l
    assert prev==rec['best_loss']
    if prev is not None:assert G.canon(rec['best_program'])==G.canon(rec['progress'][-1]['program'])
    cert=rec['certificate'];checked=0;used=0
    if cert is None:assert rec['status']=='unresolved'
    elif cert['kind']=='v180_global_obstruction':
        assert not possible and rec['status']=='certified_obstruction'
        w=cert['obstruction']
        if w['kind']=='alternative_violation':assert b[w['row']] and not c[w['row']]
        elif w['kind']=='antecedent_violation':assert a[w['row']] and not c[w['row']]
        elif w['kind']=='strict_gap':assert sum(cc and not aa for aa,cc in zip(a,c))==w['gap']<2
        else:raise AssertionError(w)
        assert V.verify(task,cert)==rec['verification']
    else:
        assert possible and rec['status']=='certified_cut'
        local=V.validate_catalogue(dict(kind='v184_definitions',entries=cert['definitions']))
        assert all(k in defs and G.canon(v)==G.canon(defs[k]) for k,v in local.items())
        p=G.decode_data(cert['program']);assert G.infer(p,types,local)=='bool'
        x=[val(p,r,local) for r in rows]
        assert all(type(v) is bool for v in x) and independent_loss(x,obs)==0
        assert G.canon(p)==G.canon(rec['best_program']) and rec['best_loss']==0
        assert V.verify(task,cert)==rec['verification'];checked=n;used=len(local)
    return dict(rows=n,possible=possible,checked_cut_rows=checked,used_definitions=used)

def train_replay():
    cat=V.empty();total=0;certified=0;promoted=0
    for j in read(ROOT/'training/jobs.json'):
        p=ROOT/j['input'];t=read(p);out=ROOT/'training/results'/j['id'];r=read(out/'answer.json');s=read(out/'promotion.json');new=read(out/'catalogue.json')
        assert r['input_sha256']==hashlib.sha256(p.read_bytes()).hexdigest()
        check(t,r,cat)
        assert s['before']==G.digest(cat) and s['after']==G.digest(new) and new['entries'][:len(cat['entries'])]==cat['entries']
        assert s['solve_paid']==r['paid'] and sum(s['promotion_counts'].values())==s['promotion_paid'] and s['solve_paid']+s['promotion_paid']<=30000
        fresh=new['entries'][len(cat['entries']):];assert [x['name'] for x in fresh]==s['added']
        V.validate_catalogue(new)
        if r['status']!='certified_cut':assert not fresh
        else:
            certified+=1;types=tuple(x['type'] for x in t['inputs']);c=r['certificate'];possible=set()
            for node in G.walk_expr(G.decode_data(c['program'])):
                if node[0] not in ('op','call'):continue
                ids=[]
                def close(e):
                    if e[0]=='arg':
                        if e[1] not in ids:ids.append(e[1])
                        return ('arg',ids.index(e[1]))
                    if e[0]=='const':return e
                    return (e[0],e[1],*(close(x) for x in e[2:]))
                body=close(node);ins=tuple(types[i] for i in ids)
                possible.add(G.canon((ins,body)))
            assert all(G.canon((d['inputs'],d['body'])) in possible for d in fresh)
        total+=s['solve_paid']+s['promotion_paid'];promoted+=len(fresh);cat=new
    assert G.canon(cat)==G.canon(read(ROOT/'knowledge.json'))
    assert total==read(ROOT/'training/summary.json')['total_paid']
    print('Training replay',certified,'certified',promoted,'definitions',total,'paid',flush=True)

def main():
    train_replay();knowledge=read(ROOT/'knowledge.json');rr=[];aggregates={}
    for cohort in ('regression','fresh'):
        for mode in V.MODES:
            group=[]
            for j in read(ROOT/'cases/jobs.json'):
                if j['cohort']!=cohort:continue
                out=ROOT/'results'/cohort/mode/j['id'];p=ROOT/j['input'];proc=read(out/'process.json')
                z=dict(cohort=cohort,mode=mode,id=j['id'],phase=j['phase'],description=j['description'],cpu=proc['cpu_user']+proc['cpu_system'],wall=proc['elapsed_seconds'])
                if proc['exit_code'] or proc['watchdog'] or not (out/'answer.json').exists():z.update(status='process_failure',paid=0)
                else:
                    r=read(out/'answer.json');assert r['input_sha256']==hashlib.sha256(p.read_bytes()).hexdigest() and r['mode']==mode
                    t=read(p);facts=check(t,r,knowledge if mode.endswith('transfer') else V.empty()) if mode in V.NEW else legacy(t,r)
                    assert (j['phase']=='negative')==(not facts['possible'])
                    (out/'replay.json').write_text(json.dumps(facts,indent=1)+'\n')
                    z.update(status=r['status'],paid=r['paid'],reason=r['reason'],**facts)
                    if mode in V.NEW:
                        z.update(depth=r['depth'],layers_completed=r['layers_completed'],states=r['stats'].get('states',0),call_trials=r['stats'].get('call_trials',0),seed_count=len(r['seed_programs']),best_loss=r['best_loss'],primitive_rows=r['stats'].get('primitive_rows',0))
                        if r['status']=='certified_cut':z.update(primitive_cost=r['certificate']['primitive_cost'],grammar_cost=r['certificate']['grammar_cost'])
                    elif r['status']=='certified_cut':z.update(primitive_cost=r['certificate']['expanded_cost'],grammar_cost=r['certificate']['separator_cost'])
                group.append(z)
            rr+=group
            ag=dict(total=len(group),cuts=sum(x['status']=='certified_cut' for x in group),obstructions=sum(x['status']=='certified_obstruction' for x in group),
                failures=sum(x['status']=='process_failure' for x in group),paid=sum(x['paid'] for x in group),cpu=sum(x['cpu'] for x in group),
                named_successes=sum(x['status']=='certified_cut' and x.get('used_definitions',0)>0 for x in group),
                solved_paid=sum(x['paid'] for x in group if x['status']=='certified_cut'))
            aggregates[cohort+'/'+mode]=ag;print(cohort,mode,ag,flush=True)
    (ROOT/'summary.json').write_text(json.dumps(dict(aggregates=aggregates,rows=rr),indent=1)+'\n')
    print('Replayed',len(rr),'primary records',flush=True)
if __name__=='__main__':main()
