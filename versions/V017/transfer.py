import itertools as it,math,time,json,pathlib
P=pathlib.Path(__file__).parent

def word_next(s,k):
    i=k-1;j=i+1
    while i and s[i-1]==s[k-1]:i-=1
    while j<len(s) and s[j]==s[k-1]:j+=1
    return s[i:j]+s[:i]+s[j:]

def runs(s):return tuple((x,len(list(g))) for x,g in it.groupby(s))
def run_next(s,k):
    i=0
    while k>s[i][1]:k-=s[i][1];i+=1
    q=(s[i],)+s[:i]+s[i+1:];out=[]
    for x,l in q:
        if out and out[-1][0]==x:out[-1]=(x,out[-1][1]+l)
        else:out.append((x,l))
    return tuple(out)

def success(s,k,next_fn,terminal):
    seen=set();steps=0
    while s not in seen:
        if terminal(s):return True,steps
        seen.add(s);s=next_fn(s,k);steps+=1
    return False,steps

def coin():
    out=[];start=time.perf_counter()
    for n in range(1,9):
        good=[True]*(2*n);count=0;steps=[0,0];times=[0.,0.];counter={}
        for a in it.combinations(range(2*n),n):
            pos=set(a);s=''.join('A' if i in pos else 'B' for i in range(2*n));r=runs(s)
            for k in range(1,2*n+1):
                t=time.perf_counter();u,x=success(s,k,word_next,lambda w:w[:n]==w[0]*n);times[0]+=time.perf_counter()-t
                t=time.perf_counter();v,y=success(r,k,run_next,lambda w:w[0][1]==n);times[1]+=time.perf_counter()-t
                assert (u,x)==(v,y);steps[0]+=x;steps[1]+=y;count+=1
                if not u:good[k-1]=False;counter.setdefault(k,s)
        assert [i+1 for i,b in enumerate(good) if b]==list(range(n,(3*n+1)//2+1))
        out.append(dict(n=n,words=math.comb(2*n,n),cases=count,good=[i+1 for i,b in enumerate(good) if b],counterexamples=counter,transitions=steps,seconds=times))
    return out,time.perf_counter()-start

def cycles(m,E):
    return [list((0,)+p) for p in it.permutations(range(1,m)) if p[0]<p[-1] and all(tuple(sorted((a,b))) in E for a,b in zip((0,)+p,p+(0,)))]
def graph():
    out=[];example={(0,1),(0,2),(1,2),(1,3),(2,3),(0,4),(3,4)}
    ex=cycles(5,example);assert len(ex)==2
    for m in range(3,6):
        ed=list(it.combinations(range(m),2));deg=clique=multi=0
        for z in range(1<<len(ed)):
            E={p for j,p in enumerate(ed) if z>>j&1};down=[{i for i in range(j) if (i,j) in E} for j in range(m)]
            if max(map(len,down))>2:continue
            deg+=1;c=cycles(m,E)
            if len(c)>1:multi+=1
            if not all(all(p in E for p in it.combinations(sorted(d),2)) for d in down):continue
            clique+=1;assert len(c)<=1
        out.append(dict(n=m,total=1<<len(ed),lower_degree_bound=deg,with_multiple_cycles=multi,clique_order=clique))
    return out,ex

def primes():
    ps=[n for n in range(3,102,2) if all(n%d for d in range(2,math.isqrt(n)+1))];edges=groups=triples=0;zero=0
    for r in ps:
        by={}
        for p in ps:
            if p>=r:break
            for x in range(r):
                k=p*r-x*x-x
                if k<=0:break
                by.setdefault(k,[]).append((p,x));edges+=1
        groups+=len(by)
        for k,ls in by.items():
            assert len(ls)<=2
            if len(ls)==2:
                (p,x),(q,y)=ls;assert p!=q and x+y==r-1
                d=1+4*(p*q-k);assert d>=1 and math.isqrt(d)**2==d
                z=(p+q-r-1)//2;assert p*q==z*z+z+k
                triples+=1;zero+=int(d==1)
    return dict(primes=len(ps),edge_parameter_cases=edges,groups=groups,shortcut_checks=triples,zero_shortcuts=zero)
if __name__=='__main__':
    c,t=coin();g,e=graph();p=primes();o={'coin':c,'coin_wall_seconds':t,'graphs':g,'counterexample_cycles':e,'prime':p}
    (P/'transfer_results.json').write_text(json.dumps(o,indent=2)+'\n');print(json.dumps(o,indent=2))
