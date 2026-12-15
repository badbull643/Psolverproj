PARAMS={'N':7}
N=param('N');S,w,c=map(var,('S','w','c'));G=integers(1,N)
# A curved residue band, with a second independent exceptional condition.
PROBLEM=maximum(S,subsets(G),card(S),exists(w,G,forall(c,S,~((((w*c+2*w+c*c)%11<2)|((w+c)%5==1))&(c!=w)))))
