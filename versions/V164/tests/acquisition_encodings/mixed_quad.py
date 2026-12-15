PARAMS={'N':6}
N=param('N'); S,a,b,c,d=map(var,('S','a','b','c','d'));G=integers(1,N)
bad_single=(a==b)&(b==c)&(c==d)&(a%4==0)
bad_quad=(a<b)&(b<c)&(c<d)&(a+d==b+c)
PROBLEM=maximum(S,subsets(G),card(S),forall(a,S,forall(b,S,forall(c,S,forall(d,S,~(bad_single|bad_quad))))))
