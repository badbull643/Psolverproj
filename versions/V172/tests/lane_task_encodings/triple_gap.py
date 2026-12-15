PARAMS={'N':7}
N=param('N');S,a,b,c=map(var,('S','a','b','c'));G=integers(1,N)
bp=(a==b)&(b<c)&((c-a)%3==2)
bt=(a<b)&(b<c)&(2*b==a+c+1)
PROBLEM=maximum(S,subsets(G),card(S),forall(a,S,forall(b,S,forall(c,S,~(bp|bt)))))
