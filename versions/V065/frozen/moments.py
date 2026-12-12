"""Explicit obstruction to the static quadratic refutation, independent of solver."""
from families import triangle

def check(r,gap):
    assert r>=3 and gap>=4 and gap%4==0
    n,A=triangle(r,gap);k=r+gap;q=3+gap
    # 3 x q live rectangle, paired identities on remaining rows and columns.
    def describe(e):
        j,i=divmod(e,r+3)
        if i<r:
            if i<3 and j<q:return (i,j)
            return int(i>=3 and j==q+i-3)
        return int(i==r+2)
    def mean(t):return 1 if type(t)==tuple else t
    def pair(a,b):
        if type(a)==int or type(b)==int:return mean(a)*mean(b)
        if a==b:return 1
        i,j=a;l,h=b
        if i==l or j==h:return 0
        return int(((l-i)%3==1)==(0<(h-j)%q<=q//2))
    X=[describe(e) for e in range(len(A))]
    Z=[[pair(a,b) for b in X] for a in X]
    for i,a in enumerate(A):
        assert Z[i][i]==mean(X[i])
        for j,b in enumerate(A):
            assert Z[i][j]==Z[j][i]
            if i!=j and a&b:assert Z[i][j]==0
    for u in range(n):
        L=[i for i,a in enumerate(A) if a>>u&1]
        assert sum(mean(X[i]) for i in L)%2==1
        for j in range(len(A)):
            assert sum(Z[i][j] for i in L)%2==mean(X[j])
    return n*(len(A)+1)
if __name__=='__main__':
    print(sum(check(r,g) for r in range(3,11) for g in (4,8,12)),'base and multiplied equations verified across 24 explicit models')
