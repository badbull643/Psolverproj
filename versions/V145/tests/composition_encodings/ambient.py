PARAMS={'N':6}
N=param('N');S,a=var('S'),var('a');G=integers(1,N)
PROBLEM=minimum(S,subsets(G),card(S),forall(a,G,(a==N)|member(a,S)|member(a+1,S)))
