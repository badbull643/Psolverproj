PARAMS={'N':7}
N=param('N');S,a,b,c=map(var,('S','a','b','c'));G=integers(1,N)
PROBLEM=maximum(S,subsets(G),card(S),forall(a,S,forall(b,S,forall(c,S,~((a<b)&(b<c)&((2*b==a+c)|(a+b+c==N+2)))))))
