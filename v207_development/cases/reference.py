"""Independent exact reference program. No psolve imports or certificate reuse."""
import itertools,json
from pathlib import Path
def chain(n,values,allowed,weight=lambda i,x:0):
    d={x:(1,weight(0,x)) for x in values}
    for i in range(1,n):
        nd={}
        for y in values:
            ns=ss=0
            for x,(m,s) in d.items():
                if allowed(x,y):ns+=m;ss+=s+m*weight(i,y)
            nd[y]=(ns,ss)
        d=nd
    return sum(m for m,s in d.values()),sum(s for m,s in d.values())
a=[x for x in range(1,730001) if x%23==8]
b=[y for y in range(-180,181) if y*y<=21904 and y%11==6]
c=[x for x in range(-600000,600001) if x%31==12]
e=[y for y in range(1,260001) if y%17==9]
answers=[
    3*sum(x*x for x in a)*len(b)-sum(y**3 for y in b)*len(a),
    sum(14641<=x*x<=96721 and x%13==4 for x in range(-160000,175001)),
    chain(38,range(3),lambda x,y:x+y!=3)[0],
    sum(sum(x)==2 for x in itertools.product((0,1),repeat=3))**12,
    chain(25,range(3),lambda x,y:x!=y,lambda i,x:(i+1)*x*x)[1],
    3**12+3,
    chain(12,(0,1),lambda x,y:x*y==0)[0]**2,
    sum(x*x for x in c)*len(e)+5*sum(e)*len(c),
    sum(x+2*y<=63 and (x-y)%8==3 for x in range(1,39) for y in range(1,42)),
    False,
    'sqrt(34)',
    sum(sum(q)==60 for q in itertools.combinations(range(1,25),6))
]
Path(__file__).with_name('references.json').write_text(json.dumps({f'{i:02}':{'answer':v} for i,v in enumerate(answers,1)},indent=1)+'\n')
