PARAMS={'N':5}
N=param('N'); S,w,c=map(var,('S','w','c'));G=integers(1,N)
PROBLEM=maximum(S,subsets(G),card(S),forall(w,integers(1,2),forall(c,S,c!=w)))
