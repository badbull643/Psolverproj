from main import *
Z={}
for s,w,b,R,C,dt,d,p,ft in map(json.loads,open('results.jsonl')):
 z=Z.setdefault((s[:3],sum(w)),Counter());z['N']+=1;z['root']+=b
 z['fixedgap']+=d>R[0][0];z['check']+=dt;z['fixed']+=ft
 for j,r in enumerate(R):
    z['states'+str(j)]+=r[2]['states'];z['time'+str(j)]+=r[3];z['tests'+str(j)]+=r[2].get('tests',0)
    z['used'+str(j)]+=bool(C[j].get('blocks'))
 z['noRootUsed']+=not b and bool(C[2].get('blocks'))
 z['hidden']+=not b and bool(C[2].get('other'))
 z['less']+=R[2][2]['states']<R[0][2]['states']
 z['more']+=R[2][2]['states']>R[0][2]['states']
 if not b and C[2].get('other') and z['hidden']<=3:print(s,w,R[2][0],d,R[2][2],C[2])
for k,v in Z.items():print(k,v)
