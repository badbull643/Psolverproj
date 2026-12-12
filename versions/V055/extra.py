from explore import *
def main():
    X=load('test.json');L=language()
    r=X[67]
    example=dict()
    for k,side in [('positive',r['M'][:2]),('negative',r['M'][2:])]:
        example[k]=[{a:[list(bits(z)) for z in row] for a,row in zip('AB',M)} for M in side]
    assert sum(encode(example),[])==r['M']
    with open('example.json','w') as f:json.dump(example,f,indent=1)
    R=[];tm=[]
    for rep in range(6):
        start=now()
        answers=[search(r['M'][:2],r['M'][2:],7) for r in X]
        if rep:tm.append(now()-start)
    costs={(f,i):len(Q) for f,i,Q,t in load('extension.json')[0]}
    for r,ans in zip(X,answers):
        goal=len(r['solution']) if r['solution'] else costs.get((r['family'],r['index']))
        assert ans.get('atoms')==goal and (goal!=None or ans['status']=='impossible')
    # Control 1. Both positive rooted cycles individually separate from a rooted 6-cycle.
    def cycle(n):return [[1<<((j+1)%n) for j in range(n)],[0]*n]
    C2=cycle(2);C3=cycle(3);C6=cycle(6)
    for D in [C2,C3]:assert search([D],[C6])['atoms']==len(D[0])
    assert search([C2,C3],[C6])['status']=='impossible'
    # Control 2. Loopless complete graphs, no B edges.
    def K(n):return [[((1<<n)-1)^(1<<i) for i in range(n)],[0]*n]
    for m in [2,3,4]:assert search([K(m)],[K(m-1)],6)['atoms']==m*(m-1)//2
    # Control 3. Two total negative maps require two independent restrictions.
    one=[[1],[1]];L1=[[1,2],[2,1]];L2=L1[::-1]
    assert search([one],[L1,L2])['atoms']==2
    assert fits(((0,0,0),(0,1,0)),[one,one,L1,L2])
    print('checked',len(answers),'subsets',sum(x.get('tried',0) for x in answers))
    print('exact costs',sorted(Counter(v['atoms'] for v in answers if 'atoms' in v).items()))
    save('hybrid.json',answers);save('hybrid_ns.json',tm)
if __name__=='__main__':main()
