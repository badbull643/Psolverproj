PARAMS={'N':7}
N=param('N');S,w,c=map(var,('S','w','c'));G=integers(1,N)
PROBLEM=maximum(S,subsets(G),card(S),exists(w,G,forall(c,S,~(((w*c+2)%5==0)|((w+c)%4==0)))))
