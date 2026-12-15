PARAMS={'N':7}
N=param('N');S,w,c=map(var,('S','w','c'));G=integers(1,N)
PROBLEM=maximum(S,subsets(G),card(S),exists(w,G,forall(c,S,~((2*w*c+3)%5==0))))
