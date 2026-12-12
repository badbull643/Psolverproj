from cases72 import Random,mix,layout,coords,sumxor
def fresh():
    # Three independent latent coordinates partition the inputs into eight regions.
    # Assign arbitrary allowed objects to each. No winning question or trigger type sent to learners.
    for p in [5,6,7]:
        n=2*p+1
        for d,k in enumerate(['pick','match','path']):
            size,O=layout(k);U=0
            for w in O:U|=w
            for t in range(4):
                s=725000+100*p+10*d+t;R=Random(s)
                Z=[w for w,b in mix([(1<<j,0) for j in range(n)],R)]
                X=Z[:p];eq=[w for w,b in mix([(w,0) for w in X],R)][:3];terms=[]
                for j in range(8):
                    a=0
                    for w in R.sample(O,[1,2,1+(j%2),2][t]):a|=w
                    tests=[(w,(j>>i)&1) for i,w in enumerate(eq)]
                    # variant with overlapping rules and hidden variables
                    if t==3 and j%3==1:tests.pop()
                    tests.append((R.choice(Z[p:]),R.randrange(2)))
                    if U^a:terms.append((U^a,mix(tests,R)))
                R.shuffle(terms)
                yield f'fresh_{s}',[k,size,n,X,U,terms]
