PARAMS={'N':6}
N=param('N'); S,w,c=map(var,('S','w','c'))
G=integers(1,N)
PROBLEM=minimum(S,subsets(G),card(S),exists(w,integers(1,N-2),exists(c,S,((c+w)%4==0)&(c>w))))
