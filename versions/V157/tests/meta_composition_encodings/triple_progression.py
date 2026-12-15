PARAMS={'N':6}
N=param('N'); S,a,b,c=map(var,('S','a','b','c'))
G=integers(1,N)
PROBLEM=maximum(S,subsets(G),card(S),forall(a,S,forall(b,S,forall(c,S,~((a<b)&(b<c)&(a+c==2*b))))))
