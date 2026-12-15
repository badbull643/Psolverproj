PARAMS={'N':6}
N=param('N'); S,w,c=map(var,('S','w','c'))
G=integers(1,N)
PROBLEM=maximum(S,subsets(G),card(S),forall(w,integers(1,N-2),forall(c,S,~((c<=w)&(c%2==w%2)))))
