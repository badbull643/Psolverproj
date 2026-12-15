PARAMS={'N':7}
N=param('N');S,a,b,c=map(var,('S','a','b','c'));G=integers(1,N)
# A nonaffine modular interaction and an independent asymmetric band.
PROBLEM=maximum(S,subsets(G),card(S),forall(a,S,forall(b,S,forall(c,S,~((a<b)&(b<c)&(((a*b+c*c)%7==1)|((b-a==1)&(c+b==N+2))))))))
