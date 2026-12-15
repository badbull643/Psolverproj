PARAMS={'N':6}
N=param('N'); S,a,b,c,d=map(var,('S','a','b','c','d'));G=integers(1,N)
bad_pair=(a==b)&(c==d)&(a<c)&((c-a)%2==0)
bad_quad=(a<b)&(b<c)&(c<d)&((a+b+c+d)%2==0)
PROBLEM=maximum(S,subsets(G),card(S),forall(a,S,forall(b,S,forall(c,S,forall(d,S,~(bad_pair|bad_quad))))))
