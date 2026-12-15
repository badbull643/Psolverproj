PARAMS={'N':6}
N=param('N');S,a,b,c,d=map(var,('S','a','b','c','d'));G=integers(1,N)
PROBLEM=maximum(S,subsets(G),card(S),forall(a,S,forall(b,S,forall(c,S,forall(d,S,~((a<b)&(b<c)&(c<d)&((((a*c+b*d)%7==2)&(a+d!=b+c))|((d-a==3)&((b+c)%3==1)))))))))
