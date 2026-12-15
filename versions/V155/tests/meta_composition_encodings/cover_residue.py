PARAMS={'N':6}
N=param('N'); S,w,c=map(var,('S','w','c'))
G=integers(1,N)
PROBLEM=minimum(S,subsets(G),card(S),forall(w,G,exists(c,S,((w+c)%3==0)|(c==w+1)|(c==w))))
