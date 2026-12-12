from engine import *
def vectors(m):return [x for x in range(1,1<<m) if x.bit_count()%2==0]
def cases():
    for s,(n,G) in json.load(open('previous.json')).items():
        C,b,I=encode(G,n)
        yield 'old_'+s,C,b,I,[1]*n
    R=random.Random(3701)
    for m in range(6,9):
        for j in range(30):
            while True:
                C=R.sample(vectors(m),m+1)
                if len(span(C))==m-1:break
            yield f'w{m}_{j}',C,1,[(1<<m)-1],[R.randint(1,4) for _ in C]
    R=random.Random(3702)
    for j in range(30):
        C=[R.randrange(1,512) for i in range(6+j%3)]
        yield 'load'+str(j),C,R.randrange(512),{'bins':[7,56,448]},[R.randint(1,4) for _ in C]
    for m in [4,5]:
        j=0
        for k in range(m-1,8):
            for C in combinations(vectors(m),k):
                if len(span(C))!=m-1:continue
                yield f'e{m}_{j}',list(C),1,[(1<<m)-1],[1]*k
                j+=1
if __name__=='__main__':
    t=clock();D=list(cases());json.dump(D,open('cases.json','w'));print(len(D),clock()-t)
