PARAMS={'N':7,'K':3}
N,K=param('N'),param('K');S,a,b,x=map(var,('S','a','b','x'))
PROBLEM=minimum(S,subsets(integers(1,N),K),total(x,S,x),forall(a,S,forall(b,S,~((a<b)&(b-a==1)))))
