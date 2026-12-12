"""Tightness examples for deterministic negatives. These are designed controls."""
from explore import search
from language import save
def trie(h):
    n=(1<<(h+1))-1;m=(1<<h)-1
    P=[[1<<(2*i+1+a if i<m else i) for i in range(n)] for a in [0,1]]
    N=[]
    for j in range(m,n):
        V=[row[:]+[1<<j] for row in P]
        for row in V:row[j]=1<<n
        N.append(V)
    return P,N
if __name__=='__main__':
    P,N=trie(1);R=search([P],N,4)
    assert R['atoms']==4 and R['variable_count']==3
    print(R)
    for h in range(4):
        P,N=trie(h);m=2**h-1
        for a in [0,1]:
            for i in range(m,m+len(N)):
                assert P[a][i]==1<<i
                assert [k for k,D in enumerate(N) if D[a][i]!=1<<i]==[i-m]
