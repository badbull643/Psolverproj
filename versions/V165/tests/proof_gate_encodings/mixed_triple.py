PARAMS={'N':7}
N=param('N'); S,a,b,c=map(var,('S','a','b','c'));G=integers(1,N)
bad_pair=(a==b)&(b<c)&((a+c)%3==0)
bad_triple=(a<b)&(b<c)&((a+b+c)%3==0)
PROBLEM=maximum(S,subsets(G),card(S),forall(a,S,forall(b,S,forall(c,S,~(bad_pair|bad_triple)))))
