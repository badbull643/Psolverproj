PARAMS={'N':6}
N=param('N');S,a,b,c,d=map(var,('S','a','b','c','d'));G=integers(1,N)
PROBLEM=maximum(S,subsets(G),card(S),forall(a,S,forall(b,S,forall(c,S,forall(d,S,~(((a<b)&(b<c)&(c<d)&(a+d==b+c))|((a==b)&(c==d)&(a<c)&((a+c)%3==0))))))))
