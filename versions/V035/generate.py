import random,json,time
t=time.perf_counter()
R=random.Random(3501)
def bad(A):
    S={0}
    for x in A:S|={x^v for v in S}
    return 1 in S
def sample(n):
    while True:
        A=[2*v+R.randrange(2) for v in R.sample(range(1,1<<n),n+2)]
        if bad(A):return A
def block(s,o):
    B=[2<<i for i in range(o,o+s-1)]
    return B+[sum(B)+1]
def recode(G,n):
    for _ in range(6*n):
        a,b=R.sample(range(1,n+1),2)
        G=[[x^(((x>>a)&1)<<b) for x in A] for A in G]
    return G
data={}
for n in (4,5,6):
    for i in range(18):data[f'r{n}_{i}']=[n,[sample(n) for _ in range(2+(i>=12))]]
for sizes in [(3,3),(3,4),(4,4),(3,3,3)]:
    G=[];n=0
    for s in sizes:G.append(block(s,n));n+=s-1
    k='b'+''.join(map(str,sizes));data[k]=[n,G];data[k+'mix']=[n,recode(G,n)]
U,V=recode([block(9,0),block(9,8)],128)
data['large_independent']=[128,[U,V]];data['large_identical']=[128,[U,U]]
json.dump(data,open('inputs.json','w'))
print(len(data),time.perf_counter()-t)
