"""Offline replay and independent imperative references; never imported by solver."""
import collections,copy,itertools,json,hashlib,statistics
from pathlib import Path
from psolve import growth as G, terms as T, reasoning as R
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text())
def eval_ref(e,row):
    tag,k,*aa=e
    if tag=='arg':return row[k]
    if tag=='const':return aa[0]
    assert tag=='op'
    a=[eval_ref(i,row) for i in aa]
    if k=='add':return a[0]+a[1]
    if k=='sub':return a[0]-a[1]
    if k=='mul':return a[0]*a[1]
    if k=='neg':return -a[0]
    if k=='lt':return a[0]<a[1]
    if k=='le':return a[0]<=a[1]
    if k in ('eq_i','eq_b'):return a[0]==a[1]
    if k=='not':return not a[0]
    if k=='and':return a[0] and a[1]
    if k=='or':return a[0] or a[1]
    if k in ('if_i','if_b'):return a[1] if a[0] else a[2]
    if k=='pair':return tuple(a)
    if k=='first':return a[0][0]
    if k=='second':return a[0][1]
    raise AssertionError(k)
refs={'01':lambda a:min(a),'02':lambda a:max(a),'03':lambda a:abs(a[0]),
      '05':min,'06':max,'07':lambda a:sum(a)>0,'08':lambda a:max(map(abs,a)),
      '09':lambda a:min(a[0]),'10':lambda a:tuple(sorted(a)),
      '11':lambda a:min(a[2],max(a[0],a[1])),'12':sum,
      '20':lambda a:max(a[0])>a[1]}
def reference(case,row,p):
    v=eval_ref(p,row)
    if case=='04':
        x,y,z=row;A=x>=1 and y>=1 and z>=1;B=x+y==0;C=x+y>=0
        return (not A or v) and (not(v or B) or C)
    return type(v) is type(refs[case](row)) and v==refs[case](row)
def external_rows(task,case):
    values=[-19,-7,-2,0,1,6,21]
    grids=[]
    for x in task['inputs']:
        if x['type']=='int':grids.append(values)
        elif x['type']=='pair':grids.append(list(itertools.product(values,repeat=2)))
        else:grids.append([True,False])
    if case=='11':
        grids[1]=[-19,-7,0];grids[2]=[1,6,21]
    return itertools.product(*grids)
def main():
    jobs=read(ROOT/'cases/jobs.json');rows=[];aggregates={}
    for mode in ('fixed','name','grow','cut'):
        prior=G.empty()
        for job in jobs:
            i=job['id'];path=ROOT/'results'/mode/i;task=read(ROOT/job['input']);r=read(path/'answer.json');proc=read(path/'process.json')
            before=read(path/'before.json');after=read(path/'after.json');assert before==prior
            defs,procs=G.validate_catalogue(before);G.validate_catalogue(after)
            assert proc['exit_code']==0 and not proc['watchdog']
            assert r['before_catalogue']==G.digest(before) and r['after_catalogue']==G.digest(after)
            assert r['task_digest']==G.digest(task) and r['input_sha256']==hashlib.sha256((ROOT/job['input']).read_bytes()).hexdigest()
            active=mode in ('grow','cut');assert r['active_definitions']==(list(defs) if active else []) and r['active_procedures']==(list(procs) if active else [])
            expected=copy.deepcopy(before);c=r['certificate'];evidence=None;extended=None;independent=0
            if c:
                assert c['task']==task
                if task['kind']=='proof':
                    evidence=G.verify_proof(c)
                    assert c['active_procedures']==([p.core() for p in procs.values()] if active else [])
                    new=G.promote_proof(c,expected) if mode!='fixed' else []
                else:
                    evidence=G.verify_expression(c)
                    assert c['definitions']==(list(defs.values()) if active else [])
                    _,rr=G.rows_of(task);flat=c['expansion']
                    assert all(reference(i,row,flat) for row in rr);independent=len(rr)
                    ext=list(external_rows(task,i));bad=[row for row in ext if not reference(i,row,flat)]
                    extended=dict(rows=len(ext),failed=len(bad),examples=bad[:5])
                    new=G.promote_expression(c,expected) if mode!='fixed' else []
                assert r['status']=='certified' and evidence==r['verification'] and new==r['new_definitions']
                assert job['phase']!='negative'
            else:assert r['status']=='unresolved' and not r['new_definitions']
            assert G.canon(expected)==G.canon(after)
            (path/'replay.json').write_text(json.dumps(dict(evidence=evidence,independent_reference_rows=independent,extended_grid=extended,exact_catalogue_replay=True),indent=1))
            s=r['stats'];prior=after
            rows.append(dict(id=i,mode=mode,phase=job['phase'],kind=task['kind'],status=r['status'],reason=s.get('reason') or s.get('status'),wall=proc['elapsed_seconds'],cpu=proc['cpu_user']+proc['cpu_system'],engine_time=r['elapsed_seconds'],trials=s.get('trials'),proof_states=s.get('stats',{}).get('checked'),grammar_steps=(c.get('grammar_cost',evidence.get('search_steps')) if c else None),primitive_steps=(c.get('elementary_cost',evidence.get('kernel_steps')) if c else None),used_names=c['used_names'] if c else [],new_names=r['new_definitions'],catalogue_size=len(after['entries']),independent_rows=independent,extended_grid=extended))
        subset=[r for r in rows if r['mode']==mode]
        aggregates[mode]=dict(total=len(subset),certified=sum(r['status']=='certified' for r in subset),calls_on_success=sum(bool(r['used_names']) for r in subset),catalogue_size=len(prior['entries']),expressions=sum(x['kind']=='expression' for x in prior['entries']),procedures=sum(x['kind']=='procedure' for x in prior['entries']),trials_total=sum(r['trials'] or 0 for r in subset),total_wall=sum(r['wall'] for r in subset),total_cpu=sum(r['cpu'] for r in subset),independent_reference_rows=sum(r['independent_rows'] for r in subset),extended_rows=sum(r['extended_grid']['rows'] for r in subset if r['extended_grid']),extended_failures=sum(r['extended_grid']['failed'] for r in subset if r['extended_grid']))
    (ROOT/'summary.json').write_text(json.dumps(dict(aggregates=aggregates,rows=rows),indent=1)+'\n')
    for m,v in aggregates.items():print(m,v)
    print('Verified all 80 result/catalogue chains. Negative cases have no certified answer.')
if __name__=='__main__':main()
