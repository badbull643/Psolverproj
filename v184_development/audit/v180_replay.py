"""Independent imperative replay for every finite partition, cut and skip."""
import hashlib,itertools,json,operator,collections
from pathlib import Path
from psolve import interface_search as I,growth as G
ROOT=Path(__file__).resolve().parents[1]
OPS={'add':operator.add,'sub':operator.sub,'mul':operator.mul,'neg':operator.neg,'lt':operator.lt,
'le':operator.le,'eq':operator.eq,'ne':operator.ne,'eq_i':operator.eq,'eq_b':operator.eq,'not':operator.not_,
'pow':operator.pow,'mod':operator.mod,'floordiv':operator.floordiv,'abs':abs,'first':lambda x:x[0],
'second':lambda x:x[1],'pair':lambda x,y:(x,y),'index':operator.getitem,'if_i':lambda p,a,b:a if p else b,
'if_b':lambda p,a,b:a if p else b,'if':lambda p,a,b:a if p else b,'and':lambda *xs:all(xs),
'or':lambda *xs:any(xs),'tuple':lambda *xs:tuple(xs)}
def read(p):return json.loads(p.read_text())
def literal(d):return tuple(literal(z) for z in d[1]) if d[0]=='tuple' else d[1]
def term(d,env):
    tag,op,args=d;assert tag=='term'
    if op=='const':return literal(args[0])
    if op=='var':return env[literal(args[0])]
    return OPS[op](*(term(x,env) for x in args))
def value(e,row):
    tag,k,*a=e
    if tag=='arg':return row[k]
    if tag=='const':return G.decode_data(a[0])
    assert tag=='op'
    return OPS[k](*(value(x,row) for x in a))
def rows_of(task):
    return list(itertools.product(*(tuple(G.decode_data(x) for x in i['values']) for i in task['inputs'])))
def partition_ref(columns,labels,facts):
    a,b,c=labels
    groups=collections.defaultdict(list)
    for i in range(len(a)):groups[tuple(col[i] for col in columns)].append(i)
    # Independent literal pair counting rather than shared aggregate code.
    aset={i for i,v in enumerate(a) if v};bad={i for i,v in enumerate(c) if not v}
    middle={i for i,v in enumerate(c) if v and not a[i]}
    pairs=0;mandatory=[];forbidden=[];optional=[]
    for v in groups.values():
        s=set(v);pairs+=len(s&aset)*len(s&bad)
        if s&aset:mandatory.append(s)
        if s&bad:forbidden.append(s)
        if not(s&aset or s&bad):optional.append(s)
    ext=any(s&middle for s in mandatory);rest=any(s&middle for s in forbidden)
    deficit=max(0,int(not ext)+int(not rest)-len(optional))
    status='collision' if pairs else 'strict_impossible' if deficit else 'feasible'
    e=dict(status=status,fibers=len(groups),collision_pairs=pairs,mandatory_extension=ext,
           forbidden_restriction=rest,optional_fibers=len(optional),strict_deficit=deficit)
    assert all(facts[k]==v for k,v in e.items()),(e,facts)
    w=facts['witness']
    if pairs:
        i,j=w;assert i in aset and j in bad and all(col[i]==col[j] for col in columns)
    else:assert w is None
    return groups
def replay(task,rec):
    rows=rows_of(task);labels=tuple(tuple(term(task[k],{'x'+str(j):v for j,v in enumerate(row)}) for row in rows) for k in ('antecedent','alternative','conclusion'))
    a,b,c=labels
    assert rec['task_digest']==G.digest(task)
    assert rec['paid']==sum(rec['counts'].get(k,0) for k in ('reference_trials','global_row','feature_trial','partition_row','fiber_scan','witness_test','separator_trials'))
    assert rec['paid']<=rec['cap']
    if rec['mode']=='v179-reference':
        assert rec['paid']==sum(x['stats']['paid_trials'] for x in rec['separator_attempts'])
    else:
        assert rec['counts'].get('separator_trials',0)==sum(x['stats']['paid_trials'] for x in rec['separator_attempts'])
    pool=rec['feature_pool'];cols=[]
    for f in pool:
        e=G.decode_data(f['expression']);col=[value(e,row) for row in rows]
        assert f['classes']==len(set(col)) and f['cost']==G.cost(e)
        assert all(G.typed(v,f['type']) for v in col)
        cols.append(col)
    traces={}
    for t in rec['trace']:
        ids=tuple(t['indices']);assert len(set(ids))==len(ids) and all(0<=i<len(pool) for i in ids)
        partition_ref([cols[i] for i in ids],labels,t['facts'])
        traces[ids]=t['facts']
    for s in rec['witness_skips']:
        i,j=s['witness'];p=tuple(s['parent']);k=s['candidate']
        assert p in traces and traces[p]['witness']==[i,j]
        assert a[i] and not c[j] and all(cols[k0][i]==cols[k0][j] for k0 in (*p,k))
    assert rec['counts'].get('witness_test',0)>=len(rec['witness_skips'])
    assert all(tuple(ids) in traces and traces[tuple(ids)]['status']=='feasible' for ids in rec['selected'])
    cert=rec['certificate'];n=0
    if cert is None:assert rec['status']=='unresolved'
    else:
        assert I.verify(task,cert)==rec['verification']
        if cert['kind']=='v180_global_obstruction':
            w=cert['obstruction'];kind=w['kind']
            if kind=='alternative_violation':assert b[w['row']] and not c[w['row']]
            elif kind=='antecedent_violation':assert a[w['row']] and not c[w['row']]
            elif kind=='strict_gap':assert sum(z and not x for x,z in zip(a,c))==w['gap']<2
            else:raise AssertionError(kind)
            assert rec['status']=='certified_obstruction'
        else:
            f=cert['features'];columns=[[value(e,row) for row in rows] for e in f]
            partition_ref(columns,labels,cert['interface'])
            l=tuple(value(cert['expansion'],row) for row in rows)
            assert all(v==value(cert['separator'],tuple(col[i] for col in columns)) for i,v in enumerate(l))
            assert all(not x or y for x,y in zip(a,l)) and all(not (y or z) or w for y,z,w in zip(l,b,c))
            assert any(y and not x for x,y in zip(a,l)) and any(w and not y for w,y in zip(c,l))
            assert rec['status']=='certified_cut';n=len(rows)
    # Raw input product contains one fiber per original row; if task-level
    # conditions hold, a strict truth-set exists as an arbitrary finite map.
    possible=all(not (x or y) or z for x,y,z in zip(a,b,c)) and sum(z and not x for x,z in zip(a,c))>=2
    if rec['status']=='certified_cut':assert possible
    if rec['status']=='certified_obstruction':assert not possible
    return dict(rows=len(rows),possible=possible,checked_cut_rows=n,interfaces=len(rec['trace']),
                rejected_interfaces=sum(t['facts']['status']!='feasible' for t in rec['trace']),
                collision_interfaces=sum(t['facts']['status']=='collision' for t in rec['trace']),
                strict_interfaces=sum(t['facts']['status']=='strict_impossible' for t in rec['trace']),
                witnessed_skips=len(rec['witness_skips']))
def main():
    jobs=read(ROOT/'cases/jobs.json');records=[];ag={}
    for mode in I.MODES:
        rr=[]
        for j in jobs:
            p=ROOT/'results'/mode/j['id'];proc=read(p/'process.json')
            rec=dict(mode=mode,id=j['id'],phase=j['phase'],description=j['description'],
                     cpu=proc['cpu_user']+proc['cpu_system'],wall=proc['elapsed_seconds'])
            if proc['exit_code']!=0 or proc['watchdog'] or not (p/'answer.json').exists():
                rec.update(status='process_failure',paid=0)
            else:
                a=read(p/'answer.json');assert a['input_sha256']==hashlib.sha256((ROOT/j['input']).read_bytes()).hexdigest() and a['mode']==mode
                facts=replay(read(ROOT/j['input']),a)
                assert (j['phase']=='negative')==(not facts['possible'])
                (p/'replay.json').write_text(json.dumps(facts,indent=1))
                c=a['certificate']
                rec.update(status=a['status'],paid=a['paid'],reason=a['reason'],counts=a['counts'],**facts)
                if c and c['kind']=='v180_cut':
                    rec.update(fibers=c['interface']['fibers'],dimensions=len(c['features']),feature_cost=c['feature_cost'],
                               separator_cost=c['separator_cost'],expanded_cost=c['expanded_cost'],
                               transformed=any(x[0]=='op' for x in c['features']))
            rr.append(rec)
        records+=rr
        ag[mode]=dict(total=len(rr),certified_cuts=sum(x['status']=='certified_cut' for x in rr),
            certified_obstructions=sum(x['status']=='certified_obstruction' for x in rr),failures=sum(x['status']=='process_failure' for x in rr),
            transformed_cuts=sum(x.get('transformed',False) for x in rr),
            compressed_cuts=sum('fibers' in x and x['fibers']<x['rows'] for x in rr),
            paid=sum(x['paid'] for x in rr),cpu=sum(x['cpu'] for x in rr),wall=sum(x['wall'] for x in rr),
            **{k:sum(x.get(k,0) for x in rr) for k in ('checked_cut_rows','interfaces','rejected_interfaces','collision_interfaces','strict_interfaces','witnessed_skips')})
        print(mode,ag[mode],flush=True)
    (ROOT/'summary.json').write_text(json.dumps(dict(aggregates=ag,rows=records),indent=1))
    print('Replayed',len(records),'records')
if __name__=='__main__':main()
