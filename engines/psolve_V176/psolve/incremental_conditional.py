"""V173: checked conditional intervals, incremental exact-table obligations.

Supplied mathematical proof rule; all branch bounds and relabel transports
are independently reconstructible. Acquisition preferences are heuristics,
never mathematical evidence. No change to inherited table/search workers.
"""
from collections import Counter, defaultdict
from copy import deepcopy
import json
from . import (conditional_decomposition as X, proof_obligations as O,
               costed_bounds as C, recursive_bounds as D, bound_composition as B,
               evidence_allocation as E, projection as P)

SPLIT_CANDIDATES=6

def discover(n,es,meter):
    """Degree pass, then a bounded split-quality pass on top-degree vertices.
    No promise of finding a separator, and no task-specific hints."""
    adj=X.primal(n,es,meter);full=(1<<n)-1;initial=X.groups(adj,full,meter)
    if initial[0].bit_count()<=B.BLOCK_CAP:return None,'already_small_components'
    for mode in ('degree','bounded_split'):
        sep=0;gg=initial
        for _ in range(X.WIDTH):
            active=full^sep;large=gg[0];vs=X.indices(large)
            meter.tick('separator_candidates',len(vs))
            order=sorted(vs,key=lambda i:(-(adj[i]&large).bit_count(),i))
            if mode=='degree':i=order[0]
            else:
                options=[]
                for i in order[:SPLIT_CANDIDATES]:
                    trial=X.groups(adj,active^(1<<i),meter)
                    sizes=[m.bit_count() for m in trial]
                    meter.tick('separator_candidates')
                    options.append((max(sizes,default=0),sum(k for k in sizes if k>B.BLOCK_CAP),-(adj[i]&large).bit_count(),i))
                i=min(options)[-1]
            sep|=1<<i;gg=X.groups(adj,full^sep,meter)
            if max((m.bit_count() for m in gg),default=0)<=B.BLOCK_CAP:
                return (X.indices(sep),tuple(sorted(X.indices(m) for m in gg))),mode
    return None,'bounded_discovery_unresolved'

def packed(edges):
    used=0;out=[]
    for e in edges:
        if not e&used:out.append(e);used|=e
    return tuple(out)

def cheap(k,es,meter):
    """Three witnessed greedy orders and three explicit disjoint packs.
    Charge a conservative incidence-scan proxy, not a CPU prediction."""
    deg=[0]*k;inc=[[] for _ in range(k)]
    incid=sum(e.bit_count() for e in es)
    meter.tick('local_envelope',4*k+4*incid+4*len(es))
    for e in es:
        for i in X.indices(e):deg[i]+=1;inc[i].append(e)
    orders=(tuple(range(k)),tuple(reversed(range(k))),tuple(sorted(range(k),key=lambda i:(deg[i],i))))
    masks=[]
    for order in orders:
        w=0
        for i in order:
            z=w|(1<<i)
            if not any(e&z==e for e in inc[i]):w=z
        masks.append(w)
    w=max(masks,key=lambda m:(m.bit_count(),-m))
    packs=[packed(es),packed(sorted(es,key=lambda e:(e.bit_count(),-e))),
           packed(sorted(es,key=lambda e:(e.bit_count(),sum(deg[i] for i in X.indices(e)),e)))]
    pack=max(packs,key=lambda p:(len(p),tuple(-x for x in p)))
    if any(e&w==e for e in es) or w.bit_count()>k-len(pack):raise ValueError('invalid envelope')
    return dict(lower=w.bit_count(),upper=k-len(pack),witness=w,pack=pack)

def fingerprint(k,es,meter):
    """Only an inexpensive necessary condition for isomorphism."""
    meter.tick('fingerprint',k+sum(1+e.bit_count() for e in es))
    arities=tuple(sorted(e.bit_count() for e in es))
    sig=[[] for _ in range(k)]
    for e in es:
        for i in X.indices(e):sig[i].append(e.bit_count())
    return k,arities,tuple(sorted(tuple(sorted(v)) for v in sig))

def transport_mask(m,order):
    return X.mask(i for i,j in enumerate(order) if m>>j&1)

def transport_bound(b,order,meter):
    meter.tick('bound_transport',len(order)*(1+len(b['pack'])))
    return dict(lower=b['lower'],upper=b['upper'],witness=transport_mask(b['witness'],order),
                pack=tuple(transport_mask(e,order) for e in b['pack']))

def prepare(n,es,sep,blocks,meter,mode):
    raw_branches,raw_patterns,detail=X.prepare(n,es,sep,blocks,meter,False)
    envelopes={key:cheap(k,ce,meter) for key,(k,ce) in sorted(raw_patterns.items())}
    meter.tick('mapping_assembly',len(raw_patterns)+detail['pattern_occurrences']+len(raw_branches))
    mappings={key:(ce,tuple(range(k)),envelopes[key]) for key,(k,ce) in raw_patterns.items()}
    counts=Counter();buckets=defaultdict(list)
    # All positional evidence is built first. Optional canonicalization is
    # transactional by bucket; a cutoff retains the already valid route.
    if mode!='positional':
        try:
            for key,(k,ce) in sorted(raw_patterns.items()):
                buckets[fingerprint(k,ce,meter)].append(key)
        except X.Cutoff:
            counts['fingerprint_cutoff']+=1;buckets={}
    for sig,keys in sorted(buckets.items()):
        k=sig[0]
        if mode=='gated' and len(keys)<2:counts['singleton_skipped']+=len(keys);continue
        if mode=='gated' and all(envelopes[key]['lower']==envelopes[key]['upper'] for key in keys):counts['cheap_exact_skipped']+=len(keys);continue
        # At most the table-work saving of perfect reuse (or one table's
        # cost for the deliberately always-canonical ablation).
        sub=X.Meter(min(meter.cap-meter.work,2*(1<<k)*max(1,len(keys)-1)))
        temp={}
        try:
            for key in sorted(keys):
                kk,ce=raw_patterns[key]
                canon,order,kind=X.canonical(kk,ce,sub)
                b=transport_bound(envelopes[key],order,sub)
                temp[key]=(canon,order,b);counts[kind]+=1
        except X.Cutoff:
            counts['bucket_cutoff']+=1;temp={}
        for name,value in sub.counts.items():meter.tick(name,value)
        mappings.update(temp)
    patterns={};bounds={};keymap={}
    for key,(ce,order,b) in sorted(mappings.items()):
        k=len(order);new=D.identity(k,ce);patterns[new]=(k,ce);keymap[key]=(new,order)
        if new not in bounds:bounds[new]=dict(b)
        else:
            old=bounds[new]
            if b['lower']>old['lower']:old.update(lower=b['lower'],witness=b['witness'])
            if b['upper']<old['upper']:old.update(upper=b['upper'],pack=b['pack'])
        if bounds[new]['lower']>bounds[new]['upper']:raise ValueError('transport contradiction')
    branches=[]
    for r in raw_branches:
        if 'conflict' in r:branches.append(r);continue
        parts=[]
        for vs,key in r['parts']:
            new,order=keymap[key];parts.append((tuple(vs[i] for i in order),new))
        branches.append(dict(chosen=r['chosen'],parts=parts))
    return branches,patterns,bounds,dict(raw_patterns=len(raw_patterns),unique_patterns=len(patterns),
        pattern_occurrences=detail['pattern_occurrences'],canonical_modes=dict(counts),canonical_mode=mode)

def intervals(branches,bounds):
    rows=[]
    for j,r in enumerate(branches):
        if 'conflict' in r:continue
        a=r['chosen'].bit_count()
        l=a+sum(bounds[key]['lower'] for _,key in r['parts'])
        u=a+sum(bounds[key]['upper'] for _,key in r['parts'])
        rows.append((j,l,u))
    if not rows:raise ValueError('missing feasible assignment')
    return max(l for _,l,_ in rows),max(u for _,_,u in rows),rows

def offers(branches,bounds,rows,incumbent,full=False):
    """Potential interval reduction (NOT guaranteed gain). A dominated
    branch contributes zero; unresolved patterns in other branches may
    still share the same exact acquisition."""
    gain=Counter();upper={}
    for j,l,u in rows:
        if not full and u<=incumbent:continue
        counts=Counter(key for _,key in branches[j]['parts'])
        for key,m in counts.items():
            b=bounds[key];gap=b['upper']-b['lower']
            if gap<=0:continue
            # Bound on possible progress up to the amount needed to retire
            # this branch, plus possible incumbent increase.
            gain[key]+=m*gap if full else min(m*gap,u-incumbent)+max(0,l+m*gap-incumbent)
            upper[key]=max(upper.get(key,0),u)
    return gain,upper

def structural_charge(n,es,sep,blocks):
    # All assignments, residual scans, witness. Per local scan/packing
    # validation included via a conservative n+|E| per block per branch.
    return X.verify_charge(n,es,sep,blocks)+(1<<len(sep))*(n+len(es)*len(blocks))

def verify(n,es,cert,live=None):
    """Independent partial conditional proof verifier; no planner or
    estimates trusted. Every feasible assignment has checked upper."""
    es=B.normalized(n,es)
    if type(cert) is not dict or set(cert)!={'kind','binding','separator','blocks','branches','tables','witness'} or cert['kind']!='conditional_interval_v1' or cert['binding']!=D.binding(n,es):
        raise ValueError('conditional interval binding')
    sep=tuple(cert['separator']);blocks=tuple(tuple(vs) for vs in cert['blocks'])
    if not 1<=len(sep)<=X.WIDTH or tuple(sorted(set(sep)))!=sep or any(type(v) is not int for v in sep):
        raise ValueError('separator')
    if tuple(sorted(blocks))!=blocks or any(tuple(sorted(set(vs)))!=vs or not 1<=len(vs)<=B.BLOCK_CAP or any(type(v) is not int for v in vs) for vs in blocks):
        raise ValueError('block schema')
    if sorted([*sep,*(v for vs in blocks for v in vs)])!=list(range(n)):raise ValueError('nonpartition')
    sm=X.mask(sep);bm=[X.mask(vs) for vs in blocks]
    for e in es:
        rem=e&~sm
        if rem and sum(rem&b==rem for b in bm)!=1:raise ValueError('crossing separator')
    tables=cert['tables'];branches=cert['branches']
    if type(tables) is not dict or len(tables)>D.MAX_PROOFS or len(branches)!=1<<len(sep):raise ValueError('branch or table count')
    verifier=D.Verifier() if live is None else live
    refs=set();scores=[]
    for j,r in enumerate(branches):
        chosen=X.mask(v for i,v in enumerate(sep) if j>>i&1)
        if type(r.get('chosen')) is not int or r['chosen']!=chosen:raise ValueError('missing assignment')
        if 'conflict' in r:
            if set(r)!={'chosen','conflict'} or type(r['conflict']) is not int or r['conflict'] not in es or r['conflict']&chosen!=r['conflict']:raise ValueError('invalid excluded assignment')
            continue
        if set(r)!={'chosen','parts','upper'} or len(r['parts'])!=len(blocks):raise ValueError('branch schema')
        if any(e&chosen==e for e in es):raise ValueError('infeasible branch not excluded')
        residual=tuple(e&~sm for e in es if not e&(sm^chosen))
        score=chosen.bit_count()
        for vs,p in zip(blocks,r['parts']):
            if tuple(sorted(p['order']))!=vs or any(type(v) is not int for v in p['order']):raise ValueError('foreign permutation')
            le=B.induced(tuple(p['order']),residual);k=len(vs)
            if set(p)=={'order','ref'}:
                ref=p['ref'];node=tables.get(ref)
                if not isinstance(node,dict) or 'table' not in node or node['size']!=k or node['edges']!=list(le):raise ValueError('foreign conditional table')
                score+=verifier.check(ref,tables);refs.add(ref)
            elif set(p)=={'order','pack'}:
                used=0
                for e in p['pack']:
                    if type(e) is not int or e not in le or used&e:raise ValueError('invalid disjoint pack')
                    used|=e
                score+=k-len(p['pack'])
            else:raise ValueError('unknown local proof')
        if type(r['upper']) is not int or r['upper']!=score:raise ValueError('wrong conditional sum')
        scores.append(score)
    if refs!=set(tables) or not scores:raise ValueError('unused tables or no feasible assignment')
    w=cert['witness']
    if w!=E.witness_certificate(n,es,w.get('mask')) or w['lower']>max(scores):raise ValueError('inconsistent conditional interval')
    return dict(lower=w['lower'],upper=max(scores),exact=w['lower']==max(scores),replay=dict(verifier.usage),
                structural_replay_proxy=structural_charge(n,es,sep,blocks))

def verify_any(n,es,cert):
    if cert.get('kind')=='conditional_interval_v1':return verify(n,es,cert)
    if cert.get('kind')=='conditional_intersection_v1':
        if set(cert)!={'kind','conditional','fallback'} or cert['conditional'].get('kind')!='conditional_interval_v1' or cert['fallback'].get('kind')!='finite_evidence_v1':raise ValueError('intersection schema')
        a=verify(n,es,cert['conditional']);b=E.verify(n,es,cert['fallback'])
        l=max(a['lower'],b['lower']);u=min(a['upper'],b['upper'])
        if l>u:raise ValueError('inconsistent intersection')
        return dict(lower=l,upper=u,exact=l==u,replay=dict(Counter(a['replay'])+Counter(b['replay'])),
            structural_replay_proxy=a['structural_replay_proxy'])
    return X.verify_any(n,es,cert)

def make_cert(n,es,sep,blocks,branches,bounds,refs,nodes):
    lo,hi,rows=intervals(branches,bounds)
    j=max(rows,key=lambda t:(t[1],-t[0]))[0];r=branches[j];w=r['chosen']
    for order,key in r['parts']:
        w|=X.mask(v for i,v in enumerate(order) if bounds[key]['witness']>>i&1)
    witness=E.witness_certificate(n,es,w)
    if witness['lower']!=lo:raise ValueError('assembled witness mismatch')
    out=[];tables={}
    for r in branches:
        if 'conflict' in r:out.append(r);continue
        parts=[]
        for order,key in r['parts']:
            if key in refs:
                ref=refs[key];parts.append(dict(order=order,ref=ref));tables[ref]=nodes[ref]
            else:parts.append(dict(order=order,pack=bounds[key]['pack']))
        u=r['chosen'].bit_count()+sum(bounds[key]['upper'] for _,key in r['parts'])
        out.append(dict(chosen=r['chosen'],parts=parts,upper=u))
    return json.loads(json.dumps(dict(kind='conditional_interval_v1',binding=D.binding(n,es),separator=sep,blocks=blocks,
             branches=out,tables=deepcopy(tables),witness=witness)))

class Controller(O.Controller):
    def __init__(self,*args,canonical_mode='gated',full=False,**kwargs):
        super().__init__(*args,**kwargs)
        if canonical_mode not in ('gated','always','positional'):raise ValueError('canonical mode')
        self.canonical_mode=canonical_mode;self.full=full;self.incremental_trace=None
    def paid(self):
        return super().paid()+self.usage['incremental_planning']+self.usage['incremental_check']+self.usage['incremental_scheduler']
    def optimize(self,g,es,limit=100000):
        n=len(g);es=B.normalized(n,es);B.integer(n,1,self.budget.max_local,'root size');B.integer(limit,0,P.MAX_NODES,'root allowance')
        if self.root_started or self.reserve:raise ValueError('one root')
        tr=dict(status='unresolved',binding=D.binding(n,es),canonical_mode=self.canonical_mode,full=self.full,steps=[])
        self.incremental_trace=tr
        meter=X.Meter(min(X.PLAN_CAP,self.remaining()//2));plan=None
        try:
            route,reason=discover(n,es,meter);tr['reason']=reason
            if route is not None:
                sep,blocks=route;tr.update(separator=sep,blocks=blocks)
                plan=prepare(n,es,sep,blocks,meter,self.canonical_mode)
        except X.Cutoff:tr['reason']='planning_cap'
        self.usage['incremental_planning']+=meter.work;tr.update(planning=meter.work,planning_counts=dict(meter.counts))
        if plan is None:return (yield from super().optimize(g,es,limit))
        branches,patterns,bounds,detail=plan;tr.update(detail)
        check=structural_charge(n,es,sep,blocks)
        tr['check_proxy']=check
        if check>self.remaining():
            tr['reason']='check_budget';return (yield from super().optimize(g,es,limit))
        # Structural charge is reserved by the absolute acquisition limit.
        lo,hi,rows=intervals(branches,bounds)
        tr.update(initial_interval=[lo,hi],initial_bounds=deepcopy(bounds),
            patterns={key:dict(size=k,edges=ce) for key,(k,ce) in patterns.items()},planned_branches=deepcopy(branches))
        tr['goals']=O.goals(self.runtime,lo,hi)
        uncertain={key for key,b in bounds.items() if b['lower']<b['upper']}
        tr['uncertain_patterns']=len(uncertain)
        refs={};keys=sorted(patterns);occ=detail['pattern_occurrences'];round_work=occ+len(patterns)+len(branches)
        # If the whole uncertain set is not affordable, hold one quarter of
        # post-check remaining work for traditional search; otherwise make
        # full capacity available. No other controller's budget is changed.
        available=self.remaining()-check
        all_entries=sum(1<<patterns[key][0] for key in uncertain)
        all_work=sum(2*(1<<patterns[key][0])+patterns[key][0]**2 for key in uncertain)+(len(uncertain)+1)*round_work
        all_fit=(all_work<=available and all_entries<=self.budget.table_entries and len(uncertain)+32<=D.MAX_PROOFS)
        hold=0 if all_fit else available//4;maxpaid=self.paid()+available-hold
        tr.update(total_uncertain_entries=all_entries,all_uncertain_fit=all_fit,fallback_hold=hold,acquisition_ceiling=maxpaid,round_proxy=round_work)
        if not self.full or all_fit:
            while (lo<hi or self.full) and self.paid()+round_work<=maxpaid:
                self.usage['incremental_scheduler']+=round_work
                gain,ups=offers(branches,bounds,rows,lo,full=self.full)
                menu=[]
                for i,key in enumerate(keys):
                    if not gain[key]:continue
                    k,_=patterns[key];entries=1<<k;cost=2*entries+k*k
                    if (self.paid()+cost<=maxpaid and self.usage['table_entries']+entries<=self.budget.table_entries and len(self.nodes)+32<D.MAX_PROOFS):
                        menu.append((i,gain[key],cost,-ups[key]))
                if not menu:break
                task,i=C.choose(self.runtime,menu);key=keys[i];k,ce=patterns[key];before=self.paid()
                job=yield from C.Controller.solve(self,tuple(range(k)),ce)
                if job is None:raise ValueError('admitted exact table missing')
                ref=job[1];refs[key]=ref;w,nchecks=O.table_witness(self.nodes[ref]['table'])
                self.usage['root_witness_checks']+=nchecks
                opt=self.nodes[ref]['table'][-1]
                if not bounds[key]['lower']<=opt<=bounds[key]['upper'] or w.bit_count()!=opt or any(e&w==e for e in ce):raise ValueError('invalid exact refinement')
                bounds[key].update(lower=opt,upper=opt,witness=w)
                a,b,rr=intervals(branches,bounds)
                if not lo<=a<=b<=hi:raise ValueError('nonmonotone checked refinement')
                tr['steps'].append(dict(task=task,menu=menu,key=key,choice=i,prior=[lo,hi],after=[a,b],
                    rows=rows,active=[j for j,l,u in rows if u>lo],exact=opt,witness=w,ref=ref,charged=self.paid()-before))
                lo,hi,rows=a,b,rr
        self.usage['incremental_check']+=check
        cert=make_cert(n,es,sep,blocks,branches,bounds,refs,self.nodes)
        v=verify(n,es,cert,self.verifier)
        if [v['lower'],v['upper']]!=[lo,hi] or self.remaining()<0:raise ValueError('conditional accounting')
        tr.update(status='closed' if lo==hi else 'partial',reason='checked_exact' if lo==hi else 'retained_partial',
            conditional_interval=[lo,hi],conditional_paid=self.paid(),acquired=len(refs),skipped_uncertain=len(uncertain)-len(refs),
            dominated=[j for j,l,u in rows if u<=lo],final_rows=rows,refs=refs)
        self.usage['conditional_name_reuses']+=sum(sum(key in refs for _,key in r.get('parts',())) for r in branches)-len(refs)
        if lo==hi:
            self.root_started=True;return cert
        fallback=yield from super().optimize(g,es,limit)
        # Inherited controller can reuse already purchased exact task names;
        # the intersection is independently certified by both inputs.
        fl=fallback['witness']['lower'];fu=self.verifier.memo[fallback['root']][1]
        tr['fallback_interval']=[fl,fu]
        tr['combined_interval']=[max(lo,fl),min(hi,fu)]
        return dict(kind='conditional_intersection_v1',conditional=cert,fallback=fallback)
