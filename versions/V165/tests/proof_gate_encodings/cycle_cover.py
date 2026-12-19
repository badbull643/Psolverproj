PARAMS={'N':6}
N=param('N'); S,w,c=map(var,('S','w','c'));G=integers(1,N)
PROBLEM=minimum(S,subsets(G),card(S),forall(w,G,exists(c,S,((c-w)%N==0)|((c-w)%N==2))))
