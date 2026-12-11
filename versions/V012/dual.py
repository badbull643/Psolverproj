import json,time,statistics
from fractions import Fraction as F
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
P=json.loads(Path('protocol.json').read_text()); DP=json.loads(Path('dual_protocol.json').read_text())
def certify(c):
    n=c['n']; pos=[(m,F(a)) for m,a in c['terms'] if F(a)>0];neg=[(m,-F(a)) for m,a in c['terms'] if F(a)<0]; a,b=len(pos),len(neg); N=a+b*(n+1)
    if not neg:return dict(status='not-found',reason='no-negatives',variables=N)
    A=[]; rhs=[]
    # u_i >= h_j + g_j*(alpha_i-beta_j), u_i>=0
    for i,(alpha,_) in enumerate(pos):
        for j,(beta,_) in enumerate(neg):
            row=np.zeros(N);row[i]=-1;row[a+j*(n+1)]=1;row[a+j*(n+1)+1:a+(j+1)*(n+1)]=np.array(alpha)-np.array(beta);A.append(row);rhs.append(0)
    row=np.zeros(N)
    for i,(_,m) in enumerate(pos):row[i]=float(m)
    for j,(_,m) in enumerate(neg):row[a+j*(n+1)]=-float(m)
    A.append(row);rhs.append(-1)
    sol=linprog(np.zeros(N),A_ub=A,b_ub=rhs,bounds=[(0,None)]*a+[(None,None)]*(N-a),method='highs')
    r=dict(variables=N,rows=len(A),lp_status=int(sol.status),lp_iterations=int(sol.nit))
    if not sol.success:return dict(r,status='not-found',reason='numerical-LP-no-solution')
    pieces=[]
    for j,(beta,_) in enumerate(neg):
        h,*g=[F(float(v)).limit_denominator(DP['denominator_cap']) for v in sol.x[a+j*(n+1):a+(j+1)*(n+1)]]
        pieces.append([h-sum(v*m for v,m in zip(g,beta)),*g])
    def phi(m):return max([F(0)]+[p[0]+sum(v*t for v,t in zip(p[1:],m)) for p in pieces])
    gap=sum(F(a)*phi(m) for m,a in c['terms'])
    if gap>=0:return dict(r,status='not-found',reason='rational-reconstruction-failed')
    # Drop unnecessary pieces, preserving strict separation; charge the work.
    tried=0
    for k in range(len(pieces)-1,-1,-1):
        old=pieces.pop(k);tried+=1;g=sum(F(a)*phi(m) for m,a in c['terms'])
        if g>=0:pieces.insert(k,old)
    gap=sum(F(a)*phi(m) for m,a in c['terms'])
    return dict(r,status='obstruction',pieces=[[str(v) for v in p] for p in pieces],gap=str(gap),pruning_attempts=tried)
if __name__=='__main__':
    out=[]
    for rep in range(DP['repetitions']):
        for c in P['cases']:
            t=time.perf_counter_ns();r=certify(c);out.append(dict(rep=rep,case=c['name'],ms=(time.perf_counter_ns()-t)/1e6,**r))
    Path('dual_results.json').write_text(json.dumps(out,indent=2)+'\n')
    print([(r['case'],r['status'],r.get('gap'),len(r.get('pieces',[]))) for r in out if r['rep']==0]);print('median total ms',sum(statistics.median(r['ms'] for r in out if r['case']==c['name']) for c in P['cases']))
