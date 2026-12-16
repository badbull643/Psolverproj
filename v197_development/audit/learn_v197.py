"""Bounded, deterministic V197 training on archived checked B proof cuts.
No fresh inputs or evaluation answers are used. Stop rather than tune if
no recurrent capability-bearing cut validates on distinct source contexts.
"""
import collections,hashlib,json,shutil,time
from pathlib import Path
from psolve import base_objects as O,capability_learning as L,capability_engine as C,mission_engine as E,mission as M,residual_unified as U
ROOT=Path(__file__).resolve().parents[1]
PARENT=ROOT.parent/'archive_verify_v196/v196_development'
EXCLUDE={('v188_breadth','16'),('v193_fresh','15'),('v194_fresh','12'),('regression_exposed','S5'),('regression_fresh','C3'),('v191_fresh','06'),('v195_fresh','13'),('v195_fresh','01'),('v195_fresh','02'),('v196_fresh','04')}
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def prepare():
    source=ROOT/'training_sources';source.mkdir()
    summ=E.read(PARENT/'summary_v196.json');chosen=[];excluded=[]
    jobs=E.read(ROOT/'cases/jobs.json')+E.read(ROOT/'cases/v194_jobs.json')+E.read(ROOT/'cases/v195_jobs.json')+E.read(ROOT/'cases/v196_jobs.json')
    by={(j['cohort'],j['id']):j for j in jobs}
    # The family is deliberately selected: ablate the supplied native
    # fibre capability, not every inherited proof rule at once. No hand-
    # selection of instances, slot numbers or result values within family.
    for r in summ['rows']:
        if r['mode']!='shared' or not r['correct'] or r['child']!='proof/fibre-evaluate':continue
        c,i=r['cohort'],r['id'];p=PARENT/'results_v196'/c/'shared'/i/'answer.json';d=ROOT/by[c,i]['input']
        if (c,i) in EXCLUDE:excluded.append([c,i,'exposed development/diagnostic']);continue
        a=E.read(p);td=M.digest(E.read(d));assert td==a['task_digest']
        part='validation' if int(td[:8],16)%3==0 else 'fit'
        chosen.append(dict(cohort=c,id=i,input=str(d.relative_to(ROOT)),source=str(p.relative_to(PARENT)),task_digest=td,partition=part,cap=by[c,i]['cap'],source_sha256=digest(p),input_sha256=digest(d)))
    chosen.sort(key=lambda x:(x['task_digest'],x['cohort'],x['id']))
    if len(chosen)>64:raise ValueError('bounded source count exceeded')
    seen=set()
    for row in chosen:
        assert row['task_digest'] not in seen;seen.add(row['task_digest'])
        f=source/(row['task_digest']+'.json');shutil.copy2(PARENT/row['source'],f);assert digest(f)==row['source_sha256']
        row['archived_source']=str(f.relative_to(ROOT))
    E.dump(ROOT/'training_manifest.json',dict(parent='2e3826ab2e396c43cabe5d9475d99347bde8d1df',source_archive_sha256='c2dcd3a881bc35701ec5951146a372bd962b692508098c943aec1561ad908c98',eligible_total=len(chosen)+len(excluded),selected=chosen,excluded=excluded))
def train():
    start=time.monotonic();m=U.Meter(25000000,start+120);a=O.Arena(m)
    manifest=E.read(ROOT/'training_manifest.json')
    rows=[];groups=collections.defaultdict(list);validation=[];source_paid=0;errors=[]
    for j in manifest['selected']:
        d=E.read(ROOT/j['input']);r=E.read(ROOT/j['archived_source'])
        try:
            assert digest(ROOT/j['input'])==j['input_sha256'] and digest(ROOT/j['archived_source'])==j['source_sha256']
            v,paid=C.verify(d,r['certificate'],j['cap'],time.monotonic()+15);source_paid+=paid
            assert E.norm(v)==r['answer']
            w=a.unpack(r['certificate']);assert w.args[0] is __import__('psolve.base_engine',fromlist=['mission_task']).mission_task(a,d)
            found=0
            for root,inside in L.cuts(w,m):
                if not list(L.visible_contracts(root,inside,m)):continue
                facts=L.boundary(root,inside,m)
                if not facts:continue
                key=L.shape(root,inside,m);gid=j['task_digest']+':'+str(found);found+=1
                sample=(gid,j,root,inside,facts)
                if j['partition']=='fit':groups[key].append(sample)
                else:validation.append(sample)
            rows.append(dict(task_digest=j['task_digest'],partition=j['partition'],source_replay_paid=paid,eligible_cuts=found))
        except (AssertionError,*L.B.REJECT,U.Stop) as ex:errors.append(dict(task_digest=j['task_digest'],error=repr(ex)))
    candidates=[];hits=[];validations=[];rejects=[]
    for group in groups.values():
        # Distinct source contexts only, at most four alignments jointly.
        samples=[];seen=set()
        for sample in group:
            if sample[1]['task_digest'] not in seen:samples.append(sample);seen.add(sample[1]['task_digest'])
        if len(samples)<2:continue
        chosen=samples[:4]
        try:
            s=L.Generalizer(a,m,[x[3] for x in chosen]).scheme([x[2] for x in chosen])
            if not all(any(w is r for w in L.apply(a,s,r.args[0],facts,m)) for _,_,r,_,facts in chosen):raise L.Invalid('source reconstruction failed')
            wire=a.pack(s);n=L.name(wire)
            if any(x['name']==n for x in candidates):continue
            if len(candidates)>=16:break
            passed=set();detail=[]
            for gid,j,r,_,facts in validation:
                before=m.paid
                try:
                    for w in L.apply(a,s,r.args[0],facts,m):
                        if w is not r:continue
                        # Exact new checker starts empty; no memo authority.
                        C.Checker(a,m).check(r.args[0],w);passed.add(gid)
                        detail.append(dict(cut=gid,task_digest=j['task_digest'],replayed=True,paid=m.paid-before));break
                except L.B.REJECT as ex:detail.append(dict(cut=gid,replayed=False,error=repr(ex),paid=m.paid-before))
            candidates.append(dict(name=n,scheme=wire,source_contexts=[x[1]['task_digest'] for x in chosen],recurrence=len(samples)))
            hits.append(passed);validations.append(dict(name=n,validation_contexts=len({g.split(':')[0] for g in passed}),hits=sorted(passed),records=detail))
        except (*L.B.REJECT,U.Stop) as ex:rejects.append(dict(source=[x[1]['task_digest'] for x in chosen],error=repr(ex)))
    selected,portfolio=L.select_portfolio(candidates,hits)
    distinct=len({g.split(':')[0] for g in portfolio['hits']})
    gate=bool(selected and distinct>=2 and not errors)
    # Strip concrete source information from invocation file. The full
    # candidate/provenance archive remains in training_report only.
    lib=[dict(name=x['name'],scheme=x['scheme']) for x in selected] if gate else []
    E.dump(ROOT/'learned_library.json',lib)
    E.dump(ROOT/'training_report.json',dict(gate=gate,source_records=rows,errors=errors,candidates=candidates,validation=validations,rejected_groups=rejects,portfolio=portfolio,selected_names=[x['name'] for x in lib],validation_distinct_contexts=distinct,fit_cut_groups=len(groups),validation_cuts=len(validation),source_replay_paid=source_paid,construction_and_validation_paid=m.paid,total_paid=source_paid+m.paid,elapsed=time.monotonic()-start,work=dict(m.count)))
    print('gate',gate,'sources',len(rows),'candidates',len(candidates),'selected',len(lib),'validation',distinct,'paid',source_paid+m.paid)
if __name__=='__main__':
    import sys
    if sys.argv[1:] == ['prepare']:prepare()
    elif sys.argv[1:] == ['train']:train()
    else:raise SystemExit('prepare or train')
