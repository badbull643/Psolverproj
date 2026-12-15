"""Post-freeze diagnostic only: larger instances, no fit or policy change."""
from symbolic_control_experiment import *
def main():
    f=frozen();records=[]
    for tag,N in [('triple_progression',30),('cover_residue',32),('avoid_fibers',20),('choose_fiber',20),('any_pair',20)]:
        z=read(ROOT/(tag+'_adaptive.json'))
        if z['best'] is None:
            records.append(dict(encoding=tag,N=N,rejection='no checked adaptive program'));continue
        c=ctx(dict(encoding=tag,parameters=dict(N=N)),f)
        p=A.distill(c,R.decode(z['best']['expanded']))
        start=time.process_time_ns()
        try:
            cert=A.certificate(c,p);A.verify(cert)
            result=A.optimize(c,cert,node_cap=f['solve_cap'],count_cap=f['count_cap'],restarts=f['restarts'],seed=f['seed'])
            rec=dict(encoding=tag,N=N,certificate=cert,result=result,cpu_ns=time.process_time_ns()-start)
            print(tag,N,'rows',len(R.decode(cert['candidate_rows'])),'visits',cert['visits'],'result',None if result is None else (result['status'],result['lower'],result['upper']),flush=True)
        except (A.Unsupported,ValueError,TypeError) as e:
            rec=dict(encoding=tag,N=N,rejection=str(e),cpu_ns=time.process_time_ns()-start);print(tag,N,'rejected',e,flush=True)
        records.append(rec)
    if '--replay' in sys.argv:
        old=read(ROOT/'larger_transfer.json')
        strip=lambda v:{k:x for k,x in v.items() if k!='cpu_ns'}
        assert [strip(v) for v in records]==[strip(v) for v in old]
        print('exact larger-transfer replay passed',len(records),flush=True)
    else:save(ROOT/'larger_transfer.json',records)
if __name__=='__main__':main()
