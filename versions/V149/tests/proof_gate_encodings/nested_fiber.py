PARAMS={'N':7}
N=param('N'); S,w,c=map(var,('S','w','c'));G=integers(1,N)
small=(w%3==1)&((c-w)%N<=1)
large=(w%3!=1)&((c-w+1)%N<=3)
PROBLEM=minimum(S,subsets(G),card(S),forall(w,G,exists(c,S,small|large)))
