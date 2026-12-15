PARAMS={'N':7,'K':3}
N,K=param('N'),param('K');S,a=var('S'),var('a')
PROBLEM=count(S,subsets(integers(1,N),K),forall(a,S,(a==N)|member(a+1,S)))
