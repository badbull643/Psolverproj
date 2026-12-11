"""Exploratory conditional join on already evaluated cases. No claim of blind validation."""
import itertools as it,json,time
from collections import defaultdict
from engine import Machine,memo,order,Cap

def components(adj,b,w):
    unseen=set(range(len(adj)))-set(b); out=[]
    while unseen:
        v=min(unseen); unseen.remove(v); q=[v]; g=[]
        while q:
            u=q.pop();g.append(u);w['graph_vertex_visits']+=1;w['graph_neighbor_scans']+=len(adj[u]); z=adj[u]&unseen;unseen-=z;q.extend(z)
        out.append(sorted(g))
    return out

def find(c,w):
    n=c['n'];adj=[set() for _ in range(n)]
    for f in c['factors']:
        for u,v in it.combinations(f['scope'],2):adj[u].add(v);adj[v].add(u);w['graph_edge_insertions']+=1
    if all(len(x)==n-1 for x in adj) and n>4:return 'no-separator',None,None
    for k in range(4):
        for b in it.combinations(range(n),k):
            if w['candidates']>=4000:return 'search-cap',None,None
            w['candidates']+=1;g=components(adj,b,w)
            if len(g)>=2 and 4*max(map(len,g))<=3*(n-k):return 'found',b,g
    return 'no-separator',None,None

def conditioned(c,b,values,groups,w):
    a=dict(zip(b,values));owner={v:i for i,g in enumerate(groups) for v in g};maps=[{v:i for i,v in enumerate(g)} for g in groups];factors=[[] for g in groups]
    for f in c['factors']:
        w['conditioned_factors']+=1;s=f['scope'];known=[i for i,v in enumerate(s) if v in a];left=[i for i,v in enumerate(s) if v not in a];k=f['kind'];new={'kind':k}
        if k=='table':
            allowed=[]
            for row in f['allowed']:
                w['conditioned_table_rows']+=1
                if all(row[i]==a[s[i]] for i in known):allowed.append([row[i] for i in left])
            if not allowed:return None
            new['allowed']=allowed
        else:
            z=f['rhs']-sum(f['coeff'][i]*a[s[i]] for i in known);new.update(rhs=z,mod=f.get('mod'),coeff=[f['coeff'][i] for i in left])
            if not left and (z if k=='sum' else z%f['mod']):return None
        if not left:continue
        j=owner[s[left[0]]];assert all(owner[s[i]]==j for i in left);new['scope']=[maps[j][s[i]] for i in left];factors[j].append(new)
    return [dict(n=len(g),d=c['d'],factors=fs) for g,fs in zip(groups,factors)]

def run(c):
    w=defaultdict(int,cap=200000);t=time.perf_counter();status,b,g=find(c,w);discovery=(time.perf_counter()-t)*1000;count=None;subcounts=[];cache={}
    if status=='found':
        try:
            count=0
            for x in it.product(range(c['d']),repeat=len(b)):
                w['boundary_assignments']+=1;cs=conditioned(c,b,x,g,w);v=1;row=[]
                if cs is None:v=0
                else:
                    for i,z in enumerate(cs):
                        key=(i,json.dumps(z,sort_keys=True));w['cache_key_bytes']+=len(key[1]);
                        if key not in cache:cache[key]=memo(Machine(z,order(z,'frontier',w),w))
                        else:w['cache_hits']+=1
                        y=cache[key];row.append(y);v*=y
                subcounts.append(dict(assignment=x,local_counts=row,product=v));count+=v
            status='exact'
        except Cap:status='solve-cap';count=None
    return dict(id=c['id'],status=status,boundary=b,groups=g,count=count,subcounts=subcounts,work=dict(w),discovery_ms=discovery,ms=(time.perf_counter()-t)*1000)
if __name__=='__main__':
    p=json.load(open('protocol.json'));refs=json.load(open('reference_results.json'));rs=[]
    for c in p['cases']:
        r=run(c);rs.append(r)
        if r['status']=='exact':assert r['count']==refs[r['id']]['count']
        print(r['id'],r['status'],r['boundary'],r['count'],r['work'].get('candidates'),round(r['ms'],2),flush=True)
    json.dump(rs,open('separator_results.json','w'),indent=2)
