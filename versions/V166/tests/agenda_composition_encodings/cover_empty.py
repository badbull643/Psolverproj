PARAMS={'N':4}
N=param('N'); S,w,c=map(var,('S','w','c'));G=integers(1,N)
PROBLEM=minimum(S,subsets(G),card(S),forall(w,integers(1,N+1),exists(c,S,c==w)))
