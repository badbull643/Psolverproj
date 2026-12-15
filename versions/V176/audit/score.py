"""Post-run scoring, same conservative legacy-evidence rule in control."""
import json,collections
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads(p.read_text()) if p.exists() else {}
def agree(a,b):
    if type(b) is bool:return type(a) is bool and a==b
    if isinstance(a,bool) or a is None:return False
    if isinstance(b,int):
        try:return Fraction(str(a))==b
        except Exception:return False
    return isinstance(a,str) and a.replace(' ','')==str(b).replace(' ','')
def legacy_status(a,st,how):
    if a is None:return 'no_result'
    if st in ('exhaustive','exact-structure'):
        return 'tentative_pattern' if any(x in str(how).lower() for x in ('sample','assum','conjecture','heuristic','approximate')) else 'legacy_exact_claim'
    return 'unverified_candidate' if st in ('search','partial') else 'tentative_pattern'
def row(cohort,c,arm,ref):
    id=c['id'];d=ROOT/'results'/cohort/id/arm;z=load(d/'answer.json');p=load(d/'process.json')
    a=z.get('answer');candidate=z.get('candidate');status=z.get('evidence_status')
    if arm=='V173':
        status=legacy_status(a,z.get('strength'),z.get('how',''))
        candidate=a if status!='legacy_exact_claim' else None
        answer=a if status=='legacy_exact_claim' else None
    else:answer=a
    if not z:status='timeout' if p.get('status')=='external_timeout' else 'crash' if p.get('exit_code') not in (0,None) else 'missing'
    raw=answer if answer is not None else candidate
    n=z.get('native_route',{});iv=z.get('interval')
    valid=bool(iv[0]<=ref['answer']<=iv[1]) if iv and ref.get('exact') and type(ref['answer']) is int else None
    return dict(cohort=cohort,id=id,arm=arm,domain=c['domain'],difficulty=c['difficulty'],status=status,strength=z.get('strength'),
        exact_answer=answer,candidate=candidate,raw_value=raw,reference=ref.get('answer'),reference_exact=ref.get('exact'),reference_method=ref.get('method'),
        exact_match=bool(ref.get('exact') and answer is not None and agree(answer,ref['answer'])),
        wrong_exact=bool(ref.get('exact') and answer is not None and not agree(answer,ref['answer'])),
        raw_match=bool(ref.get('exact') and raw is not None and agree(raw,ref['answer'])),
        wrong_raw=bool(ref.get('exact') and raw is not None and not agree(raw,ref['answer'])),
        interval=iv,interval_covers_reference=valid,native=n.get('status'),native_reason=n.get('reason'),
        native_paid=n.get('paid'),native_seconds=n.get('worker_elapsed',n.get('elapsed')),projection_seconds=n.get('projection_seconds'),
        native_controller_seconds=n.get('controller_seconds'),legacy_allocated=z.get('legacy_allocated_seconds'),
        legacy_error=z.get('legacy_error'),wall=p.get('seconds',0),cpu=p.get('cpu_user',0)+p.get('cpu_system',0),exit_code=p.get('exit_code'),
        legacy_claim=z.get('legacy_claim'),how=z.get('how'),evidence_conflict=z.get('evidence_conflict'))
def aggregate(s):
 return dict(runs=len(s),references_exact=sum(bool(x['reference_exact']) for x in s),exact_match=sum(x['exact_match'] for x in s),wrong_exact=sum(x['wrong_exact'] for x in s),
       raw_match=sum(x['raw_match'] for x in s),wrong_raw=sum(x['wrong_raw'] for x in s),status=dict(collections.Counter(x['status'] for x in s)),
       native=dict(collections.Counter(x['native'] for x in s if x['native'] is not None)),intervals=sum(x['interval'] is not None for x in s),
       intervals_cover=sum(x['interval_covers_reference'] is True for x in s),intervals_conflict=sum(x['interval_covers_reference'] is False for x in s),
       native_paid=sum(x['native_paid'] or 0 for x in s),cpu=round(sum(x['cpu'] for x in s),3),wall=round(sum(x['wall'] for x in s),3),
       over_6s=sum(x['wall']>6 for x in s),legacy_errors=sum(x['legacy_error'] is not None for x in s))
def main():
 refs=load(ROOT/'references.json');z=[]
 for co in ['exposed','fresh']:
    cases=load(ROOT/'cases'/co/'index.json')
    for c in cases:
        for arm in ['V173','V175']:z.append(row(co,c,arm,refs[co][c['id']]))
 ag={}
 for co in ['exposed','fresh','all']:
    ag[co]={}
    for arm in ['V173','V175']:
        s=[x for x in z if (co=='all' or x['cohort']==co) and x['arm']==arm];ag[co][arm]=aggregate(s)
        print(co,arm,ag[co][arm])
        for group in ['difficulty','domain']:
            for k in dict.fromkeys(x[group] for x in s):
                q=[x for x in s if x[group]==k];print(group,k,len(q),sum(x['exact_match'] for x in q),sum(x['raw_match'] for x in q),dict(collections.Counter(x['status'] for x in q)))
 for co in ['exposed','fresh']:
    a={x['id']:x for x in z if x['cohort']==co and x['arm']=='V173'};b={x['id']:x for x in z if x['cohort']==co and x['arm']=='V175'}
    print(co,'new exact',[k for k in a if b[k]['exact_match'] and not a[k]['exact_match']],'lost exact',[k for k in a if a[k]['exact_match'] and not b[k]['exact_match']])
    print(co,'raw gains',[k for k in a if b[k]['raw_match'] and not a[k]['raw_match']],'raw losses',[k for k in a if a[k]['raw_match'] and not b[k]['raw_match']])
    for k,x in b.items():
        if x['native'] not in (None,'not_admitted'):
            print(co,k,'old=',a[k]['raw_value'],a[k]['status'],'new=',x['raw_value'],x['interval'],x['status'],'ref=',x['reference'],'native=',x['native'],x['native_reason'],'wall',x['wall'],'paid',x['native_paid'])
 (ROOT/'summary.json').write_text(json.dumps(dict(rows=z,aggregates=ag),indent=1,sort_keys=True)+'\n')
if __name__=='__main__':main()
