"""Input is the incidence alone. Common parsing and timers are outside search."""
from engine import ids,solve,divide,parity
from lift import charge,Limit,integer,synth,quadratic
from check64 import final,evidence
from collections import Counter
from time import perf_counter_ns as now
import json
BASE=('mrv','parts','wait','both','each')
ARMS=BASE+('cut','fixed','direct','guided','ungated')
def execute(n,A,mode,cap=12000):
    assert __debug__ and mode in ARMS
    C=Counter();D={};U=(1<<n)-1
    def search(arm,count):
        p,c,_=solve(n,A,arm,count)
        C.update(c)
        return p
    def attempt():
        if mode in BASE:return search(mode,cap)
        P=search('mrv',min(64,cap))
        if P[0]!='cap':return P
        try:
            L=[0]*n
            for j,a in enumerate(A):
                for i in ids(a):L[i]|=1<<j;charge(C,'remap')
            def local(S):
                E=0
                for j,a in enumerate(A):
                    charge(C,'remap')
                    if S&a==a:E|=1<<j
                R=Counter()
                h=parity(S,L,E,R) or divide(S,L,E,R,2,3) or divide(S,L,E,R,3,1)
                charge(C,'modwork',sum(R[x] for x in ('xor','entries','init','inspect')))
                return h
            h=local(U)
            if h:return ['no',{U:h}]
            if mode=='fixed':
                D['project']=True
                P=quadratic(n,A,C)
                if P:return P
            else:
                guided=mode in ('guided','direct')
                if guided:
                    z=integer(U,A,C)
                    if z is None:raise Limit('root unresolved')
                    D['root']=z
                    # A successful parity rounding can be checked directly.
                    odd=[j for j,a in enumerate(z) if a%2];charge(C,'round',len(A))
                    mask=0
                    for j in odd:
                        charge(C,'round')
                        if mask&A[j]:break
                        mask|=A[j]
                    else:
                        assert mask==U
                        return ['yes',odd]
                    # Attack an obligation with the most excess odd mass.
                    bad=0
                    for j in odd:bad|=1<<j;charge(C,'pivot')
                    charge(C,'pivot',3*n)
                    i=min(range(n),key=lambda x:(-(L[x]&bad).bit_count(),L[x].bit_count(),x))
                else:
                    charge(C,'pivot',n)
                    i=min(range(n),key=lambda x:L[x].bit_count())
                D['cut']=i
                B={U:['cut',i]}
                for j in ids(L[i]):
                    charge(C,'split')
                    S=U^A[j]
                    if not S:return ['yes',[j]]
                    h=local(S)
                    if h:B[S]=h;continue
                    if guided:
                        w=integer(S,A,C)
                        if w is not None:D['child']=[i,j,w]
                    break
                else:return ['no',B]
                D['partial']=[[s,h] for s,h in B.items() if s!=U]
                if (guided and 'child' in D) or mode=='ungated':
                    if mode=='guided':
                        form=synth(A,n,z,C,D)
                        if not form:raise Limit('grammar exhausted')
                        charge(C,'gate_check',evidence(n,A,D))
                    else:form=[0,0,0,1]
                    D['project']=True
                    P=quadratic(n,A,C,form)
                    if P:return P
        except Limit as e:
            D['exit']=str(e) or ('growth' if C['peak']>64 else 'work')
        # Closed branches from the initial call are deliberately not reused.
        return search('mrv',cap-C['states'])
    start=now();P=attempt();mid=now()
    audit=evidence(n,A,D)
    if mode in ('guided','direct') and D.get('project'):assert 'child' in D
    bill=final(n,A,P) if P[0]!='cap' else 0
    end=now()
    spent=C['search']+C['extra']+audit+bill
    row=dict(answer='no' if P[0]=='quad' else P[0],proof=P[0],states=C['states'],
             work=spent,score=max(10**7,spent) if P[0]=='cap' else spent,
             verify=bill,trail_check=audit,peak=C['peak'],extra=C['extra'],
             root=int('root' in D),child=int('child' in D),term=int('term' in D),
             tried=int('project' in D),stop=D.get('exit',''),bytes=len(json.dumps([P,D],separators=(',',':'))))
    return row,[P,D,dict(C)],[mid-start,end-mid]
