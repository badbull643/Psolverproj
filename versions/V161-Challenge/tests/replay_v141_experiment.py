"""Deterministic search, program, finite transport and result replay.
Historical CPU is observational: recompute gate arithmetic, not timings.
"""
from pathlib import Path
from psolve import compose_agenda as A,terms as T,reasoning as R
from psolve.spec import Spec
from compose_agenda_experiment import ROOT,FIXTURE,OLD,read,digest,path,ctx,sl,case,choose,gate,summary
def main():
    f=read(FIXTURE);z=read(ROOT/'agenda_experiment.json')
    for line in (ROOT/'evaluation_freeze.txt').read_text().splitlines():
        d,p=line.split();assert d==digest(Path(p))
    assert z['fixture_sha256']==digest(FIXTURE)
    for tag in ('universal','fiber'):
        cs=[ctx(row,f) for row in f[tag+'_train']];s=A.search(cs,**sl(f))
        assert s==z['searches'][tag]['result'];program=choose(s,cs[0]);assert program==z['programs'][tag]
        print('typed search replay',tag,s['trials'],len(s['valid']),program['name'],flush=True)
    assert read(ROOT/'distilled_programs.json')==z['programs']
    def cmp(a,b):
        a=dict(a);b=dict(b);a.pop('construction_cpu_ns');b.pop('construction_cpu_ns')
        assert A.canonical(a)==A.canonical(b)
    for part in ('training','validation'):
        rs=[]
        for tag in ('universal','fiber'):
            for row in f[tag+('_train' if part=='training' else '_validation')]:
                rs.append(case(row,f,z['programs'][tag]))
        assert len(rs)==len(z[part])
        for a,b in zip(rs,z[part]):cmp(a,b)
    old=read(OLD)
    assert len(old['prior'])==len(z['prior'])
    for row,saved in zip(old['prior'],z['prior']):cmp(case(row,f,z['programs']['universal'],row),saved)
    assert len(f['fiber_transfer'])==len(z['fiber_transfer'])
    for row,saved in zip(f['fiber_transfer'],z['fiber_transfer']):cmp(case(row,f,z['programs']['fiber']),saved)
    row=f['different_quantifier_control']
    try:A.certificate(ctx(row,f),z['programs']['fiber'])
    except A.Unsupported as exc:assert str(exc)==z['negative']['reason']
    else:raise AssertionError('invalid transfer admitted')
    for row in z['unsupported']:
        s=Spec(str(path(row['encoding'])))
        try:A.context(s.term,s.params,f['assignment_cap'])
        except A.Unsupported as exc:assert str(exc)==row['reason']
        else:raise AssertionError('out-of-scope accepted')
    assert [r['encoding'] for r in z['unsupported']]==f['unsupported']
    tim=z['timing']
    for part in ('training','validation'):
        expected=[]
        for tag in ('universal','fiber'):
            for row in f[tag+('_train' if part=='training' else '_validation')]:
                for n in f['timing_queries']:
                    for rep in range(f['timing_repeats']):
                        expected.append((tag,row['encoding'],row['parameters'],n,rep))
        assert [(x['tag'],x['encoding'],x['parameters'],x['queries'],x['repeat']) for x in tim[part]]==expected
        assert all(type(x[key]) is int and x[key]>0 for x in tim[part] for key in ('original','prepared'))
    g=gate(f,tim['training']);assert g==tim['gate'] and summary(f,tim['validation'],g)==tim['summary']
    print('V141 exact replay passed',dict(training=len(z['training']),validation=len(z['validation']),prior=len(z['prior']),coverage=len(z['fiber_transfer']),unsupported=len(z['unsupported']),negative=1),flush=True)
if __name__=='__main__':main()
