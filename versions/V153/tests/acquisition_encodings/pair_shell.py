PARAMS={'N':6}
N=param('N'); S,a,b=map(var,('S','a','b'));G=integers(1,N)
PROBLEM=maximum(S,subsets(G),card(S),forall(a,S,forall(b,S,~((a<b)&((a+b)%4==0)))))
