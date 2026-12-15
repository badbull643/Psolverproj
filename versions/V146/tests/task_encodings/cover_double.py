PARAMS={'N':7}
N=param('N');S,w,c=map(var,('S','w','c'));G=integers(1,N)
inside=((c-w)%N==0)|((c-2*w)%N==0)
PROBLEM=minimum(S,subsets(G),card(S),forall(w,G,exists(c,S,inside)))
