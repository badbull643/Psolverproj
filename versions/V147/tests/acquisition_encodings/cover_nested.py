PARAMS={'N':8}
N=param('N'); S,w,c=map(var,('S','w','c'));G=integers(1,N)
odd=(w%2==1)&((c==w)|(c==w+1))
even=(w%2==0)&(abs(w-c)<=2)
PROBLEM=minimum(S,subsets(G),card(S),forall(w,G,exists(c,S,odd|even)))
