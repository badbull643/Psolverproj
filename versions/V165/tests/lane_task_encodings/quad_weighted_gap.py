PARAMS={'N':6}
N=param('N');S,a,b,c,d=map(var,('S','a','b','c','d'));G=integers(1,N)
bad=(a<b)&(b<c)&(c<d)&((((a*b+c*d+2*a*d)%11==3)&(d-b!=c-a))|((a+c+2*b)%5==d%5))
PROBLEM=maximum(S,subsets(G),card(S),forall(a,S,forall(b,S,forall(c,S,forall(d,S,~bad)))))
