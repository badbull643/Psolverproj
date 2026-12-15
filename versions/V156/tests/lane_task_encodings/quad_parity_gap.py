PARAMS={'N':6}
N=param('N');S,a,b,c,d=map(var,('S','a','b','c','d'));G=integers(1,N)
bad=(a<b)&(b<c)&(c<d)&((((a*c-b*d)%13==4)&((a+d)%2!=(b+c)%2))|(((a+2*b+3*c+d)%7==0)&(d-a!=c-b)))
PROBLEM=maximum(S,subsets(G),card(S),forall(a,S,forall(b,S,forall(c,S,forall(d,S,~bad)))))
