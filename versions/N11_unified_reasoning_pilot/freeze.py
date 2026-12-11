import json,random
from itertools import product
R=random.Random(224)
cases=[]
def add(f,inp,expected,group='synthetic',source=None):
    cases.append(dict(id=f'{f}-{len(cases):04}',family=f,input=inp,expected=expected,group=group,source=source))
urls={'coins':'https://leetcode.com/problems/coin-change/','bits':'https://leetcode.com/problems/apply-bitwise-operations-to-make-strings-equal/','pieces':'https://leetcode.com/problems/move-pieces-to-obtain-a-string/','counting':'https://leetcode.com/problems/climbing-stairs/'}
for a,t,y in [([1,2,5],11,True),([2],3,False),([1],0,True)]:add('coins',[a,t],y,'public_decision_projection',urls['coins'])
for s,t,y in [('1010','0110',True),('11','00',False)]:add('bits',[s,t],y,'public',urls['bits'])
for s,t,y in [('_L__R__R_','L______RR',True),('R_L_','__LR',False),('_R','R_',False)]:add('pieces',[s,t],y,'public',urls['pieces'])
for n in [2,3]:add('counting',[n],None,'public_unsupported',urls['counting'])
# Systematic controls, fixed independently of observed solver outcomes.
for n in [2,3]:
    strings=[''.join(s) for s in product('01',repeat=n)]
    for s,t in product(strings,repeat=2):add('bits',[s,t],bool('1' in s)==bool('1' in t))
for n in [2,3]:
    strings=[''.join(s) for s in product('_LR',repeat=n)]
    pairs=list(product(strings,repeat=2));R.shuffle(pairs)
    for s,t in pairs[:80]:
        a=[(c,i) for i,c in enumerate(s) if c!='_'];b=[(c,i) for i,c in enumerate(t) if c!='_']
        y=len(a)==len(b) and all(c==d and (j<=i if c=='L' else j>=i) for (c,i),(d,j) in zip(a,b))
        add('pieces',[s,t],y)
for a in [[2,3],[6,9,20],[4,10],[7,11]]:
    dp=[True]+[False]*40
    for t in range(1,len(dp)):dp[t]=any(t>=v and dp[t-v] for v in a)
    for t in range(41):add('coins',[a,t],dp[t])
# Prior known limitation and standard guard controls. These are regressions, not holdouts.
for A,s,t,rev,guard,y in [([[2,-2,0],[-2,2,-1]],[0,3],[2,0],False,True,True),([[2,-3],[-2,3]],[0,2],[1,1],False,True,False),([[2,-1],[-1,2]],[0,0],[1,1],True,True,False),([[2,-1],[-1,2]],[2,2],[7,7],True,True,True),([[12]],[0],[6],True,False,False),([[2]],[0],[1000000],True,False,True),([[6,9,20]],[0],[10**30+7],False,False,True)]:add('integer',[A,s,t,rev,guard],y,'regression')
json.dump(cases,open('benchmark.json','w'),indent=2)
