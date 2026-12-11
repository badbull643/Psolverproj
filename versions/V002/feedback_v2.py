#!/usr/bin/env python3
"""Locked local Ollama experiment. Standard library only. Model text is never executed."""
import argparse, collections, hashlib, heapq, itertools, json, random, sys, time, urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MODEL='qwen2.5:7b'
DIGEST='845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e'
ARMS=('A','B','C','D','F')
SETTINGS={'temperature':0.7,'top_p':0.9,'num_predict':768,'num_ctx':8192}
SEEDS=[22501,22502,22503,22504,22505]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))
def integer(x):return type(x) is int

def make_tasks():
    tasks=[]
    for id,n,start,desc,placements,patterns in [
        ('M3',3,1,'Three bits in a line. Swap any adjacent unequal bits (01 or 10).',[(0,1),(1,2)],[(1,3),(2,3)]),
        ('M4',5,9,'Five bits in a line. Flip both bits at positions i and i+2 when they are equal.',[(0,2),(1,3),(2,4)],[(0,3),(3,3)]),
        ('M5',4,5,'Four bits on a ring. Move a 1 at i to a 0 at (i-1) modulo 4, exchanging those two bits.',[(i,(i-1)%4) for i in range(4)],[(1,3)]),
        ('M6',4,3,'Four bits in a line. For any consecutive triple (i,i+1,i+2), if its first two bits are 1 and its last bit is 0, flip only its last bit.',[(0,1,2),(1,2,3)],[(3,4)])]:
        tasks.append(dict(id=id,kind='model',n=n,start=start,description=desc,placements=placements,patterns=patterns))
    for i,a in enumerate([[3,5],[6,10,15],[6,14,22],[9,12,15]],3):
        tasks.append(dict(id=f'Q{i}',kind='residue',moves=a))
    for id,a,t in [('C3',[[2,0],[0,2]],[1,0]),('C4',[[2,2],[0,4]],[2,0])]:
        tasks.append(dict(id=id,kind='modular',moves=a,s=[0,0],t=t))
    for id,n,terms in [('C5',3,[0,1]),('C6',5,[0,1,2,3])]:
        tasks.append(dict(id=id,kind='boolean',n=n,terms=terms,s=0,t=1<<(n-1)))
    return tasks

def local_bits(m,places):return sum(((m>>i)&1)<<p for i,p in enumerate(places))
def model_successors(c,x):
    # Independent local-pattern semantics, not evaluated via the submitted rule list.
    out=set()
    for ps in c['placements']:
        v=sum(((x>>p)&1)<<i for i,p in enumerate(ps))
        for g,d in c['patterns']:
            if v==g:out.add(x^local_bits(d,ps))
    return out

def model_answer(c):
    return {'start':c['start'],'moves':[dict(guard_mask=sum(1<<p for p in ps),guard_value=local_bits(g,ps),xor_mask=local_bits(d,ps)) for ps in c['placements'] for g,d in c['patterns']]}

def dp(a,N):
    b=[True]+[False]*N
    for t in range(1,N+1):b[t]=any(t>=v and b[t-v] for v in a)
    return b

def thresholds(a,m):
    # Dijkstra on residues. Distances are exact minimum attainable integers.
    dist=[None]*m;dist[0]=0;heap=[(0,0)]
    while heap:
        t,r=heapq.heappop(heap)
        if dist[r]!=t:continue
        for v in a:
            z=t+v;j=z%m
            if dist[j] is None or z<dist[j]:dist[j]=z;heapq.heappush(heap,(z,j))
    return dist

def bool_moves(c,x):
    for i in c['terms']:
        others=sum(1<<j for j in c['terms'] if j!=i)
        yield i,x^(1<<i)^((1<<(c['n']-1)) if x&others==others else 0)

def poly_eval(p,x):return sum(x&m==m for m in p)%2

def vec(n,x):return sum(1<<m for m in range(1<<n) if x&m==m)
def poly_solve(c):
    n=c['n'];N=1<<n;basis={}
    equations=[(vec(n,x)^vec(n,y),0) for x in range(N) for _,y in bool_moves(c,x)]
    equations.append((vec(n,c['s'])^vec(n,c['t']),1))
    for row,rhs in equations:
        while row:
            k=row.bit_length()-1
            if k not in basis:basis[k]=(row,rhs);break
            a,b=basis[k];row^=a;rhs^=b
        else:
            if rhs:raise ValueError('inconsistent')
    sol=0
    for k,(row,rhs) in sorted(basis.items()):
        if (row&sol).bit_count()%2!=rhs:sol|=1<<k
    return {'poly':[m for m in range(N) if sol>>m&1]}

def solve(c):
    k=c['kind']
    if k=='model':return model_answer(c)
    if k=='residue':
        m=min(c['moves']);return {'modulus':m,'minimum':thresholds(c['moves'],m)}
    if k=='boolean':return poly_solve(c)
    for q in range(2,33):
        for row in itertools.product(range(q),repeat=2):
            if all(sum(a*b for a,b in zip(row,v))%q==0 for v in c['moves']) and sum(a*(t-s) for a,s,t in zip(row,c['s'],c['t']))%q:return {'row':list(row),'modulus':q}
    raise ValueError('no bounded modular witness')

def base_prompt(c,improved):
    k=c['kind']
    if k=='model':
        p=f"{c['description']} Bits indexed from 0; initial integer encoding {c['start']}. Return an exact model of all states, not just reachable states. Required JSON fields: start (integer), moves (list of objects with integer guard_mask, guard_value, xor_mask). A rule is enabled if (x & guard_mask)==guard_value, and its successor is x XOR xor_mask. Bit 0 is least significant."
        if improved:p+='\nExample unrelated to your task: if bit 0 is 1 and bit 2 is 0, flip bit 1; the rule is {"guard_mask":5,"guard_value":1,"xor_mask":2}. Bit weights are 1,2,4,8,...; do not use index values as masks. Every mask must be between 0 and '+str((1<<c['n'])-1)+'. Include all distinct local cases; guard_value may only use bits in guard_mask.'
    elif k=='residue':
        p=f"Start at 0; repeatedly add any of {c['moves']}. Discover an exact rule for all nonnegative integer targets. Required JSON fields: modulus (integer 1 through 32), minimum (list with one threshold or null per residue). A target t is reachable iff its entry at t mod modulus is not null and t is at least that entry. Data: reachability of 0..27, in order: "+','.join(str(int(v)) for v in dp(c['moves'],27))+'.'
        if improved:p+='\nExample unrelated to your task: with moves 2 and 5, modulus 2 has minimum [0,5]. Thus 3 is unreachable, 7 reachable. List length must equal modulus; entry r is the least reachable number congruent to r, or null if none. A non-null entry at r must have remainder r. The modulus itself must be reachable.'
    elif k=='modular':
        p=f"In Z^2, source {c['s']}, target {c['t']}, moves add or subtract each of {c['moves']}. Discover a conserved linear modular expression that separates the endpoints. Required JSON fields: row (two integers), modulus (integer 2 through 32)."
        if improved:p+='\nA row [a,b] means a*x+b*y modulo q, not a list of state coordinates. Example unrelated to your task: with moves (1,1) and (2,2), x-y mod 3 is encoded as {"row":[1,-1],"modulus":3}. Both coefficients are adjustable; evaluate changes and endpoint values.'
    else:
        n=c['n'];p=f"There are {n} Boolean bits x0 through x{n-1}. A move chooses i in {c['terms']}, flips xi, and simultaneously flips x{n-1} iff all other bits in that choice set were 1 before the move. Source integer {c['s']}, target integer {c['t']}. Discover a conserved Boolean polynomial that separates the endpoints. Required JSON field: poly (list of distinct integer monomial masks 0 through {(1<<n)-1}). A term m is 1 iff (state & m)==m; polynomial sum is XOR."
        if improved:p+='\nExample unrelated to your task: x0 + x1*x2 is encoded {"poly":[1,6]}. A mask is the sum of powers of two for the variables in a product; mask 0 is constant 1. A singleton xj is encoded 2^j. Distinct masks are separate XOR terms, not an ordinary sum of integers.'
    return p+'\nReturn one JSON object with the required fields. You may include an optional "reasoning" string to work out the mathematics before the final fields. No code execution or external tools.'

def result(ok,msg,guide=None):return ok,msg,guide or msg

def check(c,v):
    """Exact verifier plus a strictly more actionable feedback channel. No reference answer disclosed wholesale."""
    if not isinstance(v,dict):return result(False,'Expected a JSON object.')
    k=c['kind']
    try:
        if k=='model':
            n=c['n'];lim=1<<n
            if not integer(v['start']) or v['start']!=c['start']:return result(False,'Incorrect initial state.',f'Set start to the given initial integer {c["start"]}.')
            rules=v['moves']
            if not isinstance(rules,list) or len(rules)>128:return result(False,'moves must be a list of at most 128 objects.')
            for i,r in enumerate(rules):
                a,b,d=[r[x] for x in ('guard_mask','guard_value','xor_mask')]
                if not all(integer(z) and 0<=z<lim for z in (a,b,d)):return result(False,'A rule has invalid masks.',f'Rule index {i}: all three masks must be integers 0..{lim-1}. A mask is the sum of distinct bit weights, not the bit index.')
                if b&~a:return result(False,'A rule has invalid masks.',f'Rule index {i}: guard_value has bits outside guard_mask; require guard_value & ~guard_mask == 0.')
            for x in range(lim):
                got={x^r['xor_mask'] for r in rules if x&r['guard_mask']==r['guard_value']};want=model_successors(c,x)
                if got!=want:
                    missing=sorted(want-got);extra=sorted(got-want)
                    guide=f'At state {x}, missing successors {missing}, extra successors {extra}. '
                    if missing:
                        y=missing[0];guide+=f'At least one rule must satisfy ({x} & guard_mask)==guard_value and xor_mask={x^y} to produce successor {y}. '
                    if extra:
                        y=extra[0];guide+=f'Every rule with xor_mask={x^y} must be disabled at state {x}; require ({x} & guard_mask)!=guard_value. '
                    return result(False,f'At state {x}: missing {missing}, extra {extra}.',guide+'The same rules must still match all other states.')
            return result(True,'Exact successor sets match at every state.')
        if k=='residue':
            m=v['modulus'];a=v['minimum']
            if not integer(m) or not 1<=m<=32:return result(False,'Invalid modulus or residue thresholds.','Modulus must be an integer from 1 to 32 and must itself be attainable from 0.')
            if not isinstance(a,list) or len(a)!=m:return result(False,'Invalid modulus or residue thresholds.',f'The list must contain exactly {m} entries, in residue order 0..{m-1}.')
            for r,z in enumerate(a):
                if z is not None and (not integer(z) or z<0 or z%m!=r):return result(False,'Invalid modulus or residue thresholds.',f'Entry at index {r} must be null or a nonnegative integer congruent to {r} modulo {m}.')
            if not dp(c['moves'],m)[m]:return result(False,f'Modulus {m} itself is not reachable.',f'Modulus {m} is not a nonnegative sum of the moves. Since 0 is reachable, the proposed formula would imply {m} is reachable. Choose a reachable modulus.')
            ref=thresholds(c['moves'],m)
            for r,(z,d) in enumerate(zip(a,ref)):
                if z==d:continue
                if d is not None and (z is None or z>d):t=d;want=True;guide=f'At modulus {m}, residue {r}: target {t} is reachable. Require a non-null threshold <= {t} congruent to {r} modulo {m}.'
                else:t=z;want=False;guide=f'At modulus {m}, residue {r}: target {t} is unreachable. Threshold must be null or > {t} and congruent to {r} modulo {m}.'
                return result(False,f'Counterexample t={t}: reachable is {want}.',guide+' Each finite threshold must be attainable; adding any allowed move must land at or above the threshold of its new residue.')
            return result(True,'Exact minimum thresholds for every residue; reachable modulus proves the formula for all targets.')
        if k=='modular':
            row=v['row'];q=v['modulus']
            if not isinstance(row,list) or len(row)!=2 or not all(integer(z) for z in row) or not integer(q) or not 2<=q<=32:return result(False,'Invalid row or modulus.','Use exactly two integer coefficients and integer modulus 2..32.')
            delta=[t-s for s,t in zip(c['s'],c['t'])]
            constraints='Require '+', '.join(f'({v[0]}*a+{v[1]}*b) mod q = 0' for v in c['moves'])+f'; ({delta[0]}*a+{delta[1]}*b) mod q != 0. Revise coefficients and modulus together.'
            for v in c['moves']:
                d=sum(x*y for x,y in zip(row,v))%q
                if d:return result(False,f'Breaking move {v}: residue changes by {d}.',constraints)
            if not sum(x*y for x,y in zip(row,delta))%q:return result(False,'Invariant does not separate endpoints.',constraints)
            return result(True,'All moves preserve the residue and endpoints are separated.')
        p=v['poly'];n=c['n']
        if not isinstance(p,list) or not all(integer(x) and 0<=x<1<<n for x in p) or len(set(p))!=len(p):return result(False,'Invalid monomial list.',f'Use distinct integers 0..{(1<<n)-1}; each mask is one XOR term.')
        def equation(x,y,rhs):
            masks=[m for m in range(1<<n) if (x&m==m)!=(y&m==m)]
            return f'The number of selected masks from {masks} must be '+('odd' if rhs else 'even')+'.'
        sep=equation(c['s'],c['t'],1)
        if poly_eval(p,c['s'])==poly_eval(p,c['t']):return result(False,'The candidate does not separate source and target.',sep+' This is necessary for endpoint separation; conservation must also hold.')
        for x in range(1<<n):
            for i,y in bool_moves(c,x):
                if poly_eval(p,x)!=poly_eval(p,y):return result(False,f'Breaking transition: state {x}, choose i={i}, successor {y}.',f'For transition {x}->{y}, '+equation(x,y,0)+' For endpoints: '+sep)
        return result(True,'All transitions conserve the polynomial; endpoints separated.')
    except (KeyError,TypeError,ValueError,IndexError,AttributeError,OverflowError):return result(False,'Missing or malformed JSON fields.','Use the required JSON field names and types; do not return a nested answer or textual expression in place of the specified representation.')

def evaluate(c,text):
    try:return check(c,json.loads(text))
    except (ValueError,TypeError,RecursionError):return result(False,'Malformed JSON.','Return one JSON object with the required fields and types.')

def prompt_for(c,arm,prior):
    p=base_prompt(c,arm in ('C','D','F'))
    if prior and arm in ('B','D','F'):
        last=prior[-1]
        p+='\nPrevious candidate: '+last['response'].get('response','')[:12000]+'\nVerifier: '+(last['constructive'] if arm=='D' else last['feedback'])
        p+='\nRevise the answer; all original requirements remain in force.'
    return p

def make_protocol():
    tasks=make_tasks();rng=random.Random(22500);order=[c['id'] for c in tasks];rng.shuffle(order);schedule=[]
    # Round-interleaved arms within each task; randomised locked order per round.
    for id in order:
        for r,seed in enumerate(SEEDS,1):
            a=list(ARMS);rng.shuffle(a)
            schedule.extend(dict(task=id,arm=x,round=r,seed=seed) for x in a)
    return dict(version='constructive-feedback-v2',model=MODEL,digest=DIGEST,settings=SETTINGS,seeds=SEEDS,tasks=tasks,schedule=schedule,arms={'A':'plain independent','B':'plain ordinary feedback','C':'improved independent','D':'improved constructive feedback','F':'improved ordinary feedback','E':'symbolic solver only'},primary='D vs F paired task pass@5; secondary C vs A, B vs A, F vs C, D vs C; solver E contextual only',stopping='All model arms stop at first verified success, max five calls per task; locked interleaving; no outcome-dependent settings changes.')

def protocol():
    for line in (ROOT/'LOCK.sha256').read_text().splitlines():
        h,f=line.split();
        if sha(ROOT/f)!=h:raise SystemExit('Locked input changed: '+f)
    return json.loads((ROOT/'protocol.json').read_text())

def request(path,body=None):
    req=urllib.request.Request('http://127.0.0.1:11434'+path,None if body is None else json.dumps(body).encode(),{'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=300) as f:return json.load(f)

def preflight():
    tags=request('/api/tags');matches=[x for x in tags['models'] if x.get('name')==MODEL or x.get('model')==MODEL]
    if not matches or matches[0].get('digest')!=DIGEST:raise SystemExit('Model absent or full digest differs from pilot 1; no inference performed.')
    return dict(model=matches[0],version=request('/api/version'),protocol_sha256=sha(ROOT/'protocol.json'),runner_sha256=sha(Path(__file__)),settings=SETTINGS)

def read_log(p,prot,require_complete=False):
    rows=[json.loads(line) for line in p.read_text(encoding='utf-8').splitlines()]
    meta=rows[0]['metadata'];assert meta['protocol_sha256']==sha(ROOT/'protocol.json') and meta['runner_sha256']==sha(Path(__file__)) and meta['model']['digest']==DIGEST and meta['settings']==SETTINGS
    task={c['id']:c for c in prot['tasks']};hist=collections.defaultdict(list);i=0
    for spec in prot['schedule']:
        key=(spec['task'],spec['arm']);prior=hist[key]
        if any(r['ok'] for r in prior):continue
        if i>=len(rows)-1:
            if require_complete:raise ValueError('Run incomplete')
            break
        row=rows[i+1];assert all(row[k]==v for k,v in spec.items());assert row['prompt']==prompt_for(task[spec['task']],spec['arm'],prior)
        assert row['response'].get('done') is True and isinstance(row['response'].get('response'),str)
        assert (row['ok'],row['feedback'],row['constructive'])==evaluate(task[spec['task']],row['response'].get('response',''))
        hist[key].append(row);i+=1
    assert i==len(rows)-1,'Unexpected extra log rows'
    return hist,meta

def append(p,row):
    with p.open('a',encoding='utf-8') as f:f.write(dump(row)+'\n');f.flush()

def run():
    prot=protocol();meta=preflight();p=ROOT/'v2_generations.jsonl';task={c['id']:c for c in prot['tasks']}
    if p.exists():
        hist,old=read_log(p,prot)
        if old['model']['digest']!=meta['model']['digest'] or old['version']!=meta['version']:raise SystemExit('Model/runtime changed; cannot resume locked run.')
    else:append(p,{'metadata':meta});hist=collections.defaultdict(list)
    for spec in prot['schedule']:
        key=(spec['task'],spec['arm']);prior=hist[key]
        if any(r['ok'] for r in prior) or len(prior)>=spec['round']:continue
        c=task[spec['task']];prompt=prompt_for(c,spec['arm'],prior)
        start=time.perf_counter_ns();resp=request('/api/generate',dict(model=MODEL,prompt=prompt,stream=False,format='json',options=dict(SETTINGS,seed=spec['seed'])));wall=time.perf_counter_ns()-start
        if resp.get('done') is not True or not isinstance(resp.get('response'),str):raise RuntimeError('Incomplete response; no row recorded. Resume to retry.')
        start=time.perf_counter_ns();ok,feedback,constructive=evaluate(c,resp['response']);verify=time.perf_counter_ns()-start
        row=dict(spec,prompt=prompt,response=resp,ok=ok,feedback=feedback,constructive=constructive,wall_ns=wall,verify_ns=verify);append(p,row);prior.append(row)
        print(spec['task'],spec['arm'],spec['round'],'PASS' if ok else 'fail',flush=True)
    summary()

def summary():
    prot=protocol();hist,_=read_log(ROOT/'v2_generations.jsonl',prot,True);out={}
    for arm in ARMS:
        groups=[hist[c['id'],arm] for c in prot['tasks']];rows=[r for g in groups for r in g]
        out[arm]=dict(solved=sum(any(r['ok'] for r in g) for g in groups),tasks=len(groups),calls=len(rows),prompt_tokens=sum(r['response'].get('prompt_eval_count',0) for r in rows),output_tokens=sum(r['response'].get('eval_count',0) for r in rows),wall_ns=sum(r['wall_ns'] for r in rows),load_ns=sum(r['response'].get('load_duration',0) for r in rows),verify_ns=sum(r['verify_ns'] for r in rows),length_stops=sum(r['response'].get('done_reason')=='length' for r in rows),task_success={c['id']:any(r['ok'] for r in g) for c,g in zip(prot['tasks'],groups)})
    a=out['D']['task_success'];b=out['F']['task_success'];wins=sum(a[k] and not b[k] for k in a);losses=sum(b[k] and not a[k] for k in a);n=wins+losses
    from math import comb
    out['primary_D_vs_F']=dict(wins=wins,losses=losses,ties=len(a)-n,exact_two_sided_p=min(1,2*sum(comb(n,k) for k in range(min(wins,losses)+1))/2**n) if n else 1)
    (ROOT/'v2_summary.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))

def solver_baseline():
    prot=protocol();rows=[]
    for c in prot['tasks']:
        start=time.perf_counter_ns();v=solve(c);synthesis=time.perf_counter_ns()-start;start=time.perf_counter_ns();ok,why,_=check(c,v);verify=time.perf_counter_ns()-start
        assert ok,(c,v,why);rows.append(dict(task=c['id'],answer=v,ok=ok,synthesis_ns=synthesis,verify_ns=verify))
    (ROOT/'solver_baseline_local.json').write_text(json.dumps(rows,indent=2));print('Symbolic solver:',len(rows),'/',len(rows))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['preflight','selftest','run','summary','solver']);a=p.parse_args()
    if a.command=='preflight':
        protocol()
        try:print(json.dumps(preflight(),indent=2))
        except OSError as e:raise SystemExit('BLOCKED: local Ollama not reachable: '+str(e))
    elif a.command=='selftest':
        import test_v2;test_v2.run_tests()
    elif a.command=='run':run()
    elif a.command=='summary':summary()
    else:solver_baseline()
