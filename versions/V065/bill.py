"""Retrospective accounting split only. Replay the unchanged integer method on stored inputs."""
import sys
from audit65 import read,root
from analyse import write
from collections import Counter
sys.path.insert(0,str(root/'frozen'))
from lift import integer
def main():
    rows=[]
    for (trial,family,i,s,(n,A)),r,_,_ in read():
        h,(_,D,C)=r['runs']['guided']
        if not h['tried']:continue
        U=(1<<n)-1
        u,j,z=D['child']
        c=Counter();d=Counter()
        assert integer(U,A,c)==D['root'] and integer(U^A[j],A,d)==z
        assert all(c[k]+d[k]==C.get(k,0) for k in ('zinit','zscan','zops','witness_check'))
        cost=r['runs']['mrv'][0]['work']
        assert r['runs']['mrv'][0]['answer']!='cap'
        rows.append(dict(trial=trial,family=family,seed=s,plain_full=cost,root=c['extra'],child=d['extra'],signed_total=c['extra']+d['extra'],root_ratio=c['extra']/cost,signed_ratio=(c['extra']+d['extra'])/cost,proof=h['proof'],checking=h['verify']))
    write('witness_bills',rows)
    print('signed total greater',sum(x['signed_ratio']>1 for x in rows),'root alone',sum(x['root_ratio']>1 for x in rows),'n',len(rows))
    for k in ('root_ratio','signed_ratio'):print(k,min(x[k] for x in rows),max(x[k] for x in rows))
if __name__=='__main__':main()
