from itertools import product
import json
def alt(L):return sum(a*(-1)**i.bit_count() for i,a in enumerate(L))
for d in [6,7]:
 _,h,_,_,g,_=json.load(open('witness%d.json'%d))
 F=[h[y]>>g[x]&1 for y in range(8) for x in range(16)]
 T=[(1+2*y)>>g[x]&1 for y in range(2) for x in range(16)]
 if d==6:
    assert alt(F[::2])==-1 and sum(T[:16])==7 and alt(T[:16])!=0
    for i,z in enumerate(T):
        a,b,c,e,y=[i>>j&1 for j in range(5)]
        if e==0:ans=(b or c) if not a else (c and y)
        elif y==0:ans=a if c else 1-b
        else:ans=1-(b and not a)
        assert ans==z
    # Verify the disjunction of required outside cost cases from the seven-bit plan
    from menu import raw,menu,split
    G=split(bytes(g),3)
    assert (3,2,3) in menu(G[0],(1,)*3)
    assert (3,3,2) in menu(G[1],(1,)*3)
    assert raw(bytes(i==0 for i in G[1]),(1,)*3)==2
    def test(H):
        R=[bytes(x>>j&1 for x in H) for j in range(3)]
        return [raw(a,(1,)*(len(a).bit_length()-1)) for a in R],R
    A,B=split(bytes(h),0);C,D=split(A,1)
    for H,c in [(A,[1,2,1]),(B,[1,1,1]),(C,[0,0,1]),(D,[0,1,1])]:assert test(H)[0]==c
    assert test(B)[1][0]==test(B)[1][2] and test(D)[1][1]==test(D)[1][2]
 else:assert alt(F)==alt(T)==2
 print(d,'label 0 count',g.count(0),'five and seven signed sums',alt(T),alt(F))
