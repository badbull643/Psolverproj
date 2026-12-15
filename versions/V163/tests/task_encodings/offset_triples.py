PARAMS={'N':7}
N=param('N');S,a,b,c=map(var,('S','a','b','c'));G=integers(1,N)
pair=(a==b)&(b<c)&((c-a)%4==2)
triple=(a<b)&(b<c)&((a+c-2*b)%5==0)
PROBLEM=maximum(S,subsets(G),card(S),forall(a,S,forall(b,S,forall(c,S,~(pair|triple)))))
