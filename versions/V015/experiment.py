"""Finite-scope proof discovery; standard library only. Run from this directory."""
import itertools as it, json, random, time, hashlib, collections, pathlib
P=pathlib.Path(__file__).parent
PRO=json.loads((P/'protocol.json').read_text())
def tuples(d,n): return it.product(d,repeat=n)
def constraint(scope, d, pred, label):
    return {'scope':list(scope),'allowed':[list(x) for x in tuples(d,len(scope)) if pred(x)],'label':label}
def cases():
    out=[]
    def add(name,n,d,cs,expected): out.append(dict(name=name,n=n,domain=list(d),constraints=cs,expected=expected))
    for n in PRO['divisibility']['vertices']:
        d=PRO['divisibility'].get('domain_override',{}).get(str(n),PRO['divisibility']['domain']); cs=[constraint((i,i+1),d,lambda t:t[1]%t[0]==0,'divides') for i in range(n-1)]
        add(f'div_{n}',n,d,cs+[constraint((0,n-1),d,lambda t:t[1]%t[0]!=0,'negated_goal')],False)
        add(f'div_{n}_sat',n,d,cs,True)
    for h in PRO['pigeonhole']['holes']:
        d=list(range(h))
        for n in [h+1,h]:
            cs=[constraint(s,d,lambda t:t[0]!=t[1],'distinct') for s in it.combinations(range(n),2)]
            add(f'php_{n}_{h}',n,d,cs,n<=h)
    for n in PRO['signed_cycles']['vertices']:
        d=[0,1]; cs=[constraint((i,i+1),d,lambda t:t[0]==t[1],'equal') for i in range(n-1)]
        for sat in [False,True]:
            add(f'cycle_{n}'+('_sat' if sat else ''),n,d,cs+[constraint((0,n-1),d,lambda t:(t[0]==t[1])==sat,'endpoint')],sat)
    d=[0,1,2,3]
    for sat in [False,True]:
        cs=[constraint((i,),d,lambda t:t[0]<(3 if sat else 2),'list') for i in range(3)]
        cs += [constraint(s,d,lambda t:t[0]!=t[1],'distinct') for s in it.combinations(range(4),2)]
        add('hall'+('_sat' if sat else ''),4,d,cs,sat)
    d=[0,1]
    cs=[constraint(s,d,lambda t:sum(t)%2==0,'xor') for s in [(0,1,2),(1,2,3)]]
    for sat in [False,True]: add('xor'+('_sat' if sat else ''),4,d,cs+[constraint((0,3),d,lambda t:(t[0]==t[1])==sat,'endpoint')],sat)
    r=random.Random(PRO['random']['seed'])
    for i in range(PRO['random']['cases']):
        cs=[]
        for j in range(7):
            s=tuple(sorted(r.sample(range(5),r.choice([2,3])))); cs.append(constraint(s,d,lambda t:r.random()<.55,'random'))
        add(f'random_{i:02}',5,d,cs,None)
    return out

def menus(n,k,forbidden=None):
    return [s for j in range(k+1) for s in it.combinations(range(n),j) if s!=forbidden]
def compile_cs(c): return [(tuple(x['scope']),set(map(tuple,x['allowed']))) for x in c['constraints']]
def proj(t,inds): return tuple(t[i] for i in inds)
def solve(c,k,forbidden=None):
    start=time.perf_counter(); scopes=menus(c['n'],k,forbidden); cs=compile_cs(c); d=c['domain']; tables={}; counters=collections.Counter()
    predicted=sum(len(d)**len(s) for s in scopes)
    if predicted>PRO['caps']['initial_table_tuples_per_menu']: return {'status':'CAP','predicted':predicted}
    for s in scopes:
        tests=[(tuple(s.index(i) for i in z),r) for z,r in cs if set(z)<=set(s)]; a=set()
        for t in tuples(d,len(s)):
            counters['initial_tuples']+=1
            for inds,r in tests:
                counters['initial_tests']+=1
                if proj(t,inds) not in r: break
            else: a.add(t)
        tables[s]=a
    # The downward-closed scope menu contains every immediate subset of a bag.
    edges=[]; incident=collections.defaultdict(list)
    for b in scopes:
        for j in range(len(b)):
            a=b[:j]+b[j+1:]; inds=tuple(i for i in range(len(b)) if i!=j)
            e=len(edges); edges.append((a,b,inds)); incident[a].append(e); incident[b].append(e)
    q=collections.deque(range(len(edges))); queued=set(q); trace=[]
    empty=next((s for s in scopes if not tables[s]),None)
    while q and empty is None:
        e=q.popleft(); queued.remove(e); a,b,inds=edges[e]; counters['updates']+=1
        if counters['updates']>PRO['caps']['updates_per_menu']: return {'status':'CAP','counters':dict(counters)}
        olda,oldb=tables[a],tables[b]
        counters['projection_scans']+=len(oldb)
        pa={proj(t,inds) for t in oldb}; na=olda & pa
        counters['restriction_scans']+=len(oldb)
        nb={t for t in oldb if proj(t,inds) in na}
        if len(na)!=len(olda) or len(nb)!=len(oldb):
            trace.append([list(a),list(b),len(na),len(nb)]); counters['deleted']+=len(olda)+len(oldb)-len(na)-len(nb)
            for s,new,old in [(a,na,olda),(b,nb,oldb)]:
                if len(new)!=len(old):
                    tables[s]=new
                    if not new: empty=s
                    for ee in incident[s]:
                        if ee not in queued: q.append(ee);queued.add(ee)
    cert={'empty':list(empty),'trace':trace} if empty is not None else {'tables':[[list(s),[list(t) for t in sorted(tables[s])]] for s in scopes]}
    result={'status':'REFUTED' if empty is not None else 'CONSISTENT','k':k,'forbidden':list(forbidden) if forbidden is not None else None,'counters':dict(counters),'certificate':cert,'table_count':len(scopes),'elapsed_ms':(time.perf_counter()-start)*1000}
    result['cert_bytes']=len(json.dumps(cert,separators=(',',':')).encode()); return result

def direct(c):
    start=time.perf_counter(); cs=compile_cs(c); bad=[None]*len(cs); witness=None; steps=0; checks=0
    for t in tuples(c['domain'],c['n']):
        steps+=1; fails=[]
        for i,(s,r) in enumerate(cs):
            checks+=1
            if proj(t,s) not in r: fails.append(i)
        if not fails and witness is None: witness=list(t)
        if len(fails)==1 and bad[fails[0]] is None: bad[fails[0]]=list(t)
        if steps>PRO['caps']['full_assignments_per_case']: raise ValueError('cap')
    return dict(sat=witness is not None,witness=witness,indispensable=[i for i,b in enumerate(bad) if b is not None] if witness is None else None,deletion_witnesses=bad if witness is None else None,full_assignments=steps,constraint_checks=checks,elapsed_ms=(time.perf_counter()-start)*1000)

def run():
    start=time.perf_counter(); data=cases(); (P/'cases.json').write_text(json.dumps(data,indent=2)+'\n'); res=[]
    for c in data:
        d=direct(c); assert c['expected'] is None or c['expected']==d['sat']; rows=[]; forb=[]
        for k in range(max(len(x['scope']) for x in c['constraints']),c['n']+1):
            t=solve(c,k); rows.append(t)
            if t['status']=='REFUTED':
                assert not d['sat']; inp={tuple(x['scope']) for x in c['constraints']}
                for s in it.combinations(range(c['n']),k):
                    if s not in inp: forb.append(solve(c,k,s))
                break
        assert d['sat'] or rows[-1]['status']=='REFUTED'
        r=dict(name=c['name'],reference=d,levels=rows,forbidden_bags=forb);res.append(r)
        print(c['name'], 'SAT' if d['sat'] else f"UNSAT width {rows[-1]['k']}", 'necessary bags',sum(t['status']=='CONSISTENT' for t in forb),'of',len(forb),flush=True)
    (P/'results.json').write_text(json.dumps({'results':res,'run_ms':(time.perf_counter()-start)*1000},separators=(',',':'))+'\n')
if __name__=='__main__': run()
