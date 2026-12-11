"""V16 deterministic experiments. Standard library; no network or model."""
import itertools as it, math, json, random, time, platform, hashlib
from pathlib import Path
ROOT=Path(__file__).parent
P=json.loads((ROOT/'protocol.json').read_text())
RNG=random.Random(P['seed'])
def ms(t):return round((time.perf_counter()-t)*1000,3)
def powerset(s,maxlen=None):
    s=tuple(s);return [c for r in range(min(len(s),maxlen if maxlen is not None else len(s))+1) for c in it.combinations(s,r)]
def proj(rows,big,small):
    idx=[big.index(x) for x in small];return {tuple(row[i] for i in idx) for row in rows}
def evalfact(f,a):
    kind,scope,arg=f;v=[a[x] for x in scope]
    if kind=='neq':return v[0]!=v[1]
    if kind=='zero':return v[0]==0
    if kind=='union':return v[2]==(v[0]|(1<<v[1]))
    if kind=='absent':return not (v[1]&(1<<v[0]))
    if kind=='size':return v[0].bit_count()==arg
    if kind=='false':return False
    raise ValueError(kind)
def build_mask(n):
    m=n+1;facts={};steps=[]
    def add(name,k,s,arg=None,parents=None):
        facts[name]=[k,s,arg]
        if parents is not None:steps.append({'out':name,'parents':parents})
    add('zero','zero',['M0'])
    for i in range(1,m+1):
        add(f'd{i}','union',[f'M{i-1}',f'x{i}',f'M{i}'])
        for j in range(1,i):add(f'neq{j},{i}','neq',[f'x{j}',f'x{i}'])
    for i in range(1,m+1):
        add(f'a{i},0','absent',[f'x{i}','M0'],parents=['zero'])
        for j in range(1,i):add(f'a{i},{j}','absent',[f'x{i}',f'M{j}'],parents=[f'a{i},{j-1}',f'neq{j},{i}',f'd{j}'])
        add(f's{i}','size',[f'M{i}'],i,parents=['zero' if i==1 else f's{i-1}',f'a{i},{i-1}',f'd{i}'])
    add('contradiction','false',[],parents=[f's{m}'])
    return {'n':n,'facts':facts,'steps':steps}
def support(v):
    if v[0]=='x':return {int(v[1:])}
    return set(range(1,int(v[1:])+1))
def verify_mask(c):
    t=time.perf_counter();n=c['n'];fs=c['facts'];known=set(fs)-{x['out'] for x in c['steps']};maxw=maxe=maxb=tests=survivors=0
    for s in c['steps']:
        out=s['out'];ps=s['parents'];assert set(ps)<=known and out not in known
        bag=sorted({v for p in [out]+ps for v in fs[p][1]});expanded=set().union(*(support(v) for v in bag))
        maxw=max(maxw,len(bag));maxe=max(maxe,len(expanded));maxb=max(maxb,sum(n if v[0]=='M' else (n-1).bit_length() for v in bag))
        for vals in it.product(*(range(1<<n) if v[0]=='M' else range(n) for v in bag)):
            tests+=1;assert tests<=P['mask_proof']['cap_assignments_per_proof'];a=dict(zip(bag,vals))
            if all(evalfact(fs[p],a) for p in ps):
                survivors+=1;assert evalfact(fs[out],a),(n,out,a)
        known.add(out)
    assert 'contradiction' in known
    return {'n':n,'inferences':len(c['steps']),'initial_facts':len(fs)-len(c['steps']),'definitions':n+2,'width':maxw,'expanded_width':maxe,'max_bag_value_bits':maxb,'assignments_checked':tests,'premise_satisfying_assignments':survivors,'elapsed_ms':ms(t)}
def mask_profile(n):
    m=n+1;return {'n':n,'original_width':m,'extended_width_upper_bound':4,'definitions':m+1,'indispensable_pair_premises':m*(m-1)//2,'inferences':m*(m-1)//2+2*m+1,'max_value_bits_per_inference':2*n+2*(n-1).bit_length(),'mask_domain_size':str(1<<n),'explicit_update_graph_rows':str(m*n*(1<<n))}
def masks(n,k):return [sum(1<<i for i in c) for c in it.combinations(range(n),k)]
def locate(A,B,n):
    """Public interval; sum count at left; Alice sends integer, Bob sends bit."""
    l=0;h=n;bits=rounds=0;trace=[]
    assert A.bit_count()+B.bit_count()>n
    while h-l>1:
        mid=(l+h)//2;w=mid-l;mask=((1<<w)-1)<<l
        a=(A&mask).bit_count();b=(B&mask).bit_count();go_left=a+b>w
        bits+=w.bit_length()+1;rounds+=1;trace.append([l,h,a,b,go_left])
        if go_left:h=mid
        else:l=mid
    assert A&B&(1<<l)
    return l,bits,rounds,trace
def collision_exhaustive(n):
    t=time.perf_counter();pairs=conflicts=0;maxbits=0;sum_bits=0;maxrounds=0;per=[];universe=(1<<n)-1
    for k in range(1,n+1):
        As=masks(n,k);Bs=masks(n,n-k+1);count=len(As)*len(Bs);mx=0;total=0
        for A in As:
            for B in Bs:
                hole,bits,r,_=locate(A,B,n);assert (A&B)&(1<<hole)
                mx=max(mx,bits);total+=bits;maxrounds=max(maxrounds,r)
        # Every pair of distinct left inputs is incompatible in a message class.
        for A,A2 in it.combinations(As,2):
            C=universe^(A&A2);B=0
            for _ in range(n-k+1):
                low=C&-C;assert low;B|=low;C^=low
            assert A&B and A2&B and not (A&A2&B);conflicts+=1
        # Nonconstant continuation: Bob may ask a singleton hole.
        rows={tuple(bool(A&(1<<j)) for j in range(n)) for A in As};assert len(rows)==len(As)
        per.append({'k':k,'one_way_classes':len(As),'one_way_bits':(len(As)-1).bit_length(),'pairs':count,'max_interactive_bits':mx,'mean_interactive_bits':total/count})
        pairs+=count;sum_bits+=total;maxbits=max(maxbits,mx)
    return {'n':n,'pairs':pairs,'incompatible_left_pairs':conflicts,'max_bits':maxbits,'mean_bits':sum_bits/pairs,'max_rounds':maxrounds,'per_k':per,'elapsed_ms':ms(t)}
def collision_samples(n):
    t=time.perf_counter();k=(n+1)//2;r=n-k+1;batch=[]
    for _ in range(P['collision']['samples_per_n']):
        A=sum(1<<i for i in RNG.sample(range(n),k));B=sum(1<<i for i in RNG.sample(range(n),r));batch.append((A,B))
    generation=ms(t);t=time.perf_counter();out=[locate(A,B,n) for A,B in batch];interactive=ms(t)
    t=time.perf_counter();central=[(A&B & -(A&B)).bit_length()-1 for A,B in batch];direct=ms(t)
    assert all((A&B)&(1<<h) for (A,B),h in zip(batch,central))
    return {'n':n,'k':k,'r':r,'one_way_bits':(math.comb(n,k)-1).bit_length(),'full_mask_bits':n,'max_bits':max(x[1] for x in out),'mean_bits':sum(x[1] for x in out)/len(out),'max_rounds':max(x[2] for x in out),'cases':len(batch),'generation_ms':generation,'interactive_ms':interactive,'central_direct_ms':direct,'samples':[{'A':hex(A),'B':hex(B),'hole':o[0],'bits':o[1]} for (A,B),o in zip(batch,out)]}
def prefix(a):return list(it.accumulate(a,initial=0))
def locate_weighted(A,B,C,M):
    p,q,c=map(prefix,(A,B,C));l=0;h=len(A);bits=rounds=0
    if p[-1]+q[-1]<=c[-1]:return None
    while h-l>1:
        mid=(l+h)//2;w=mid-l;a=p[mid]-p[l];b=q[mid]-q[l]
        bits+=(M*w).bit_length()+1;rounds+=1
        if a+b>c[mid]-c[l]:h=mid
        else:l=mid
    assert A[l]+B[l]>C[l];return l,bits,rounds

def weighted_samples(n):
    t=time.perf_counter();batch=[];rejects=0;M=P['weighted']['load_max']
    while len(batch)<P['weighted']['samples_per_size']:
        A=[RNG.randrange(M+1) for _ in range(n)];B=[RNG.randrange(M+1) for _ in range(n)];C=[RNG.randrange(P['weighted']['capacity_max']+1) for _ in range(n)]
        if sum(A)+sum(B)<=sum(C):rejects+=1;continue
        batch.append((A,B,C))
    generation=ms(t);t=time.perf_counter();out=[locate_weighted(A,B,C,M) for A,B,C in batch];timing=ms(t)
    assert all(o and A[o[0]]+B[o[0]]>C[o[0]] for (A,B,C),o in zip(batch,out))
    t=time.perf_counter();direct=[next(i for i in range(n) if A[i]+B[i]>C[i]) for A,B,C in batch];dt=ms(t)
    return {'n':n,'cases':len(batch),'generation_ms':generation,'interactive_ms_including_prefix_sums':timing,'central_direct_ms':dt,'rejected_nonpromised':rejects,'max_bits':max(o[1] for o in out),'mean_bits':sum(o[1] for o in out)/len(out),'prefix_additions_per_case':3*n,'samples':[{'A':A,'B':B,'C':C,'hole':o[0],'bits':o[1]} for (A,B,C),o in zip(batch,out)]}
def transport_case(i):
    n=P['transport']['n'];orig=tuple(range(n));sat=i%2==0;k=3 if sat else 2;sub=powerset(orig,k);omega=[x for x in it.product(range(2),repeat=n) if RNG.randrange(3)==0] if sat else None
    if sat and not omega:omega=[(0,)*n]
    F={s:proj(omega,orig,s) if sat else set(it.product(range(2),repeat=len(s))) for s in sub}
    if not sat:
        for j in range(n-1):F[j,j+1]={(0,0),(1,1)}
        F[0,n-1]={(0,1),(1,0)}
    defs={};supports={v:(v,) for v in orig}
    for v in range(n,n+4):
        s=tuple(sorted(RNG.sample(orig,RNG.randint(0,k))));table=tuple(RNG.randrange(2) for _ in range(1<<len(s)));defs[v]=(s,table);supports[v]=s
    def E(b):return tuple(sorted(set().union(*(set(supports[v]) for v in b))))
    def push(b,e,row):
        d=dict(zip(e,row));return tuple(d[v] if v<n else defs[v][1][sum(d[w]<<(len(defs[v][0])-1-j) for j,w in enumerate(defs[v][0]))] for v in b)
    bags=[b for b in powerset(range(n+4)) if len(E(b))<=k];G={b:{push(b,E(b),r) for r in F[E(b)]} for b in bags}
    checks=0;def_checks=0;input_checks=0
    for b,rows in G.items():
        assert rows
        for j in range(len(b)):
            a=b[:j]+b[j+1:];assert proj(rows,b,a)==G[a];checks+=1
        for v,(s,tab) in defs.items():
            if set(s+(v,))<=set(b):
                for row in rows:
                    d=dict(zip(b,row));assert d[v]==tab[sum(d[w]<<(len(s)-1-j) for j,w in enumerate(s))];def_checks+=1
        # Original facts on every allowed scope (the original local family).
        for s in sub:
            if set(s)<=set(b):assert proj(rows,b,s)<=F[s];input_checks+=1
    return {'id':i,'globally_satisfiable_source':sat,'original_width':k,'bags':len(bags),'max_extended_width':max(map(len,bags)),'projection_checks':checks,'definition_checks':def_checks,'original_fact_checks':input_checks,'F':[[list(s),sorted(rows)] for s,rows in F.items()],'definitions':[[v,list(s),list(tab)] for v,(s,tab) in defs.items()],'G':[[list(s),sorted(rows)] for s,rows in G.items()]}
def main():
    t=time.perf_counter();certs=[build_mask(n) for n in P['mask_proof']['extensional_holes']];mask=[verify_mask(c) for c in certs];print('mask',mask,flush=True)
    (ROOT/'mask_certificates.json').write_text(json.dumps(certs,separators=(',',':'))+'\n')
    ex=[collision_exhaustive(n) for n in P['collision']['exhaustive_n']];print('collision exhaustive',[(x['n'],x['pairs'],x['incompatible_left_pairs']) for x in ex],flush=True)
    large=[collision_samples(n) for n in P['collision']['sample_n']];print('collision samples',[(x['n'],x['one_way_bits'],x['max_bits']) for x in large],flush=True)
    weighted=[weighted_samples(n) for n in P['weighted']['sizes']];print('weighted',[(x['n'],x['max_bits']) for x in weighted],flush=True)
    assert locate_weighted([2,0],[0,0],[1,1],8) is None # total overload absent, local overload exists
    tt=time.perf_counter();transport=[transport_case(i) for i in range(P['transport']['seed_cases'])];tm=ms(tt);print('transport',sum(x['bags'] for x in transport),sum(x['projection_checks'] for x in transport),tm,flush=True)
    (ROOT/'transport_certificates.json').write_text(json.dumps(transport,separators=(',',':'))+'\n')
    (ROOT/'samples.json').write_text(json.dumps({'collision':[{k:x[k] for k in ('n','samples')} for x in large],'weighted':[{k:x[k] for k in ('n','samples')} for x in weighted]},separators=(',',':'))+'\n')
    for x in large+weighted:del x['samples']
    result={'mask':mask,'mask_profiles':[mask_profile(n) for n in P['mask_proof']['symbolic_profile_holes']],'collision_exhaustive':ex,'collision_samples':large,'weighted':weighted,'transport':{'cases':len(transport),'obstructed_sources':sum(not x['globally_satisfiable_source'] for x in transport),'bags':sum(x['bags'] for x in transport),'projection_checks':sum(x['projection_checks'] for x in transport),'definition_checks':sum(x['definition_checks'] for x in transport),'original_fact_checks':sum(x['original_fact_checks'] for x in transport),'elapsed_ms':tm},'total_ms':ms(t),'environment':{'python':platform.python_version(),'platform':platform.platform(),'protocol_sha256':hashlib.sha256((ROOT/'protocol.json').read_bytes()).hexdigest()}}
    (ROOT/'results.json').write_text(json.dumps(result,indent=2)+'\n');print('total_ms',result['total_ms'])
if __name__=='__main__':main()
