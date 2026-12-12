import random,json
from population import rank
def extra():
    base=json.load(open('inputs.json'))
    for s in base:
        for r in s['tasks']:
            if r['k']=='overt':yield str(s['seed']),s['A'],s['b'],r['labels'],s['d'],1
    for d in range(3,7):
        n=1<<d
        for i in range(3):
            seed=699000+d*10+i
            R=random.Random(seed)
            for level in R.sample(list(range(1,d+1))+['miss'],d+1):
                p=R.sample(range(n),n);q=[p.index(j) for j in range(n)]
                actions=[[(x*2)%n+(x>>(d-1)) for x in range(n)],[x^((x&1)<<1) for x in range(n)]]
                R.shuffle(actions)
                A=[[q[g[x]] for x in p] for g in actions];b=[x&1 for x in p]
                basis=[]
                while len(basis)<d:
                    x=R.randrange(1,n)
                    if rank(basis+[x])>len(basis):basis.append(x)
                origin=R.randrange(n)
                def decode(j):
                    y=origin
                    for k,w in enumerate(basis):
                        if j>>k&1:y^=w
                    return y
                ids=R.sample(range(n),n);labels=[0]*n
                for j in range(n):
                    hit=(j<6 if level=='miss' else j<1<<level)
                    labels[q[decode(j)]]=ids[j//2*2 if hit else j]
                yield str(seed)+'_'+str(level),A,b,labels,d,level
