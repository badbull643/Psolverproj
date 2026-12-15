"""Extra exploratory N36 solver budget, selected after frozen stress."""
from acquisition_experiment import *
def main():
    f=frozen();z=read(ROOT/'progression_stress.json')
    old=next(x for x in z['records'] if x['N']==36);cert=old['certificate'];A.verify(cert)
    c=A.context(R.decode(cert['source']),cert['parameters']);cap=100000
    t=time.process_time_ns();r=A.optimize(c,cert,node_cap=cap,count_cap=f['count_cap'],restarts=f['restarts'],seed=f['seed']);cpu=time.process_time_ns()-t
    r2=A.optimize(c,cert,node_cap=cap,count_cap=f['count_cap'],restarts=f['restarts'],seed=f['seed']);assert r2==r
    save(ROOT/'progression_extension.json',dict(N=36,cap=cap,result=r,cpu_ns=cpu))
    print('N36 extension',r['lower'],r['upper'],'expanded',r['search']['expanded'],'CPU',cpu/1e9,'exact replay passed',flush=True)
if __name__=='__main__':main()
