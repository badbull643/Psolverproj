"""Frozen generic projection transfer, exact replay and honest frontier bounds."""
import hashlib,json,time
from pathlib import Path
from psolve import projection as P,reasoning as R,terms as T
from psolve.spec import Spec
from itertools import combinations
ROOT=Path('runs/v139_development');FIXTURE=Path('tests/fixtures/v139_projection_extension.json')
def path(name):return Path('encodings_T',name+'.py') if name.startswith('C') or name.startswith('O') else Path('tests/frontier_encodings',name+'.py')
def limits(f):return dict(node_cap=f['node_cap'],count_cap=f['count_cap'],restarts=f['greedy_restarts'],seed=f['seed'])
def independent_literal(s,parameters,cap=100000):
    S=s.space(parameters)
    if S.size()>cap:return None
    if s.kind=='max':
        return max((s.val(x,parameters) for x in S if s.holds(x,parameters)),default=None)
    elif s.kind=='count':return sum(s.holds(x,parameters) for x in S)
    return None
def run_case(name,params,f,check_small):
    s=Spec(str(path(name)));d=P.descriptor(s.term,params)
    t=time.process_time_ns();c=P.projection(d,f['assignment_cap']);r=P.solve(c,**limits(f));cpu=time.process_time_ns()-t
    P.verify_result(c,r)
    v=independent_literal(s,params) if check_small else None
    relation=None
    if v is not None:
        assert r['lower']<=v<=r['upper']
        if r['status']=='exact':assert v==r['lower']
        if s.space(params).size()<=4096:
            relation=T.fast(P.relation_term(c))(params);assert relation is True
            assert T.fast(R.decode(c['projected_term']))(params)==v
    w=R.decode(r['witness'])
    if w is not None:assert s.holds(w,params)
    row=dict(encoding=name,parameters=params,encoding_sha256=hashlib.sha256(path(name).read_bytes()).hexdigest(),certificate=c,result=r,original_exhaustive=v,ordinary_equivalence=relation,cpu_ns=cpu)
    print(name,params,'assignments',c['visited'],'conflicts',len(c['conflicts']),'result',r['lower'],r['upper'],r['status'],'literal',v,'CPU seconds',cpu/1e9,flush=True)
    return row
def main():
    f=json.loads(FIXTURE.read_text());digest=hashlib.sha256(FIXTURE.read_bytes()).hexdigest();assert digest==(ROOT/'projection_freeze.txt').read_text().split()[0]
    challenge=[run_case('C04',p,f,True) for p in f['challenge']]
    transfer=[run_case(r['encoding'],r['parameters'],f,True) for r in f['transfer']]
    unsupported=[]
    for n in f['unsupported']:
        s=Spec(str(path(n)))
        try:P.projection(P.descriptor(s.term,s.params),f['assignment_cap'])
        except P.Unsupported as e:unsupported.append(dict(encoding=n,reason=str(e)));print(n,'abstained',str(e),flush=True)
        else:raise AssertionError('out-of-scope input accepted')
    (ROOT/'projection_experiment.json').write_text(json.dumps(dict(fixture_sha256=digest,challenge=challenge,transfer=transfer,unsupported=unsupported),separators=(',',':')))
if __name__=='__main__':main()
