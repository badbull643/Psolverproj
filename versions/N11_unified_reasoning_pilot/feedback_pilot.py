"""Local Qwen protocol pilot, not the original ISL N224 experiment.
No model output is executed as code. All proposed objects are typed JSON data.
Run selftest/lock before any inference. Use an already-installed local Ollama model.
"""
import argparse, hashlib, json, platform, sys, time, urllib.request
from pathlib import Path
from itertools import product
from math import gcd
from collections import deque
ROOT=Path(__file__).resolve().parent
MODEL='qwen2.5:7b'; EXPECTED_PREFIX='845dbda0'; EXPECTED_SUFFIX='697e'
SEEDS=[22401,22402,22403,22404,22405]
SETTINGS={'temperature':0.7,'top_p':0.9,'num_predict':512,'num_ctx':4096}

def model_moves(case,x):
    n=case['n'];out=set()
    for i in range(n-1 if case['type']=='equal_pair' else n):
        j=(i+1)%n;a=(x>>i)&1;b=(x>>j)&1
        if (a==b if case['type']=='equal_pair' else a==1 and b==0):out.add(x^(1<<i)^(1<<j))
    return sorted(out)

def model_answer(c):
    ms=[];n=c['n']
    for i in range(n-1 if c['type']=='equal_pair' else n):
        j=(i+1)%n;mask=(1<<i)|(1<<j)
        for val in ([0,mask] if c['type']=='equal_pair' else [1<<i]):ms.append({'guard_mask':mask,'guard_value':val,'xor_mask':mask})
    return {'start':c['start'],'moves':ms}

def dp(moves,N):
    a=[True]+[False]*N
    for t in range(1,N+1):a[t]=any(t>=v and a[t-v] for v in moves)
    return a

def threshold_answer(c):
    a=min(c['moves']);v=dp(c['moves'],1000)
    return {'modulus':a,'minimum':[next((t for t in range(r,1001,a) if v[t]),None) for r in range(a)]}

def poly_ev(poly,x):return sum((x&m)==m for m in poly)%2

def poly_moves(x):
    # three separate involutions on low bits; bit 3 changes by product of other two.
    for i in range(3):
        others=7^(1<<i);yield i,x^(1<<i)^(8 if x&others==others else 0)

def cases():
    tasks=[]
    grammar='Return JSON only: {"start":integer,"moves":[{"guard_mask":integer,"guard_value":integer,"xor_mask":integer},...]}. An enabled rule satisfies (x & guard_mask)==guard_value, and its successor is x XOR xor_mask. Bit 0 is the least significant bit.'
    for case,desc in [({'id':'M1','slot':'model','n':4,'start':5,'type':'equal_pair'},'Four bits in a line; one move flips both bits of any adjacent equal pair (00 or 11). Initial integer encoding 5.'),({'id':'M2','slot':'model','n':5,'start':21,'type':'ring_shift'},'Five bits on a ring, indexed 0 through 4. A move sends a 1 at i to a 0 at (i+1) mod 5, exchanging them. Initial integer encoding 21.')]:
        tasks.append(dict(case,prompt=desc+'\n'+grammar))
    for i,moves in enumerate([[7,11,13],[8,12,18]],1):
        data=dp(moves,27);desc=f'Start at 0, repeatedly add any of {moves}. Discover a reusable exact reachability rule using residues. Return JSON only: {{"modulus": positive integer at most 32, "minimum": [threshold or null for each residue]}}. Use null for an unreachable residue. Predict t reachable iff its threshold is not null and t is at least that threshold. Training data 0..27: '+','.join(str(int(x)) for x in data)+'.'
        tasks.append(dict(id=f'Q{i}',slot='conjecture',moves=moves,prompt=desc))
    tasks.append(dict(id='C1',slot='certificate',moves=[[2,1],[1,2]],s=[0,0],t=[1,0],prompt='In Z^2, start (0,0), target (1,0), permitted moves add or subtract (2,1),(1,2). Give a linear modular invariant proving impossibility. Return JSON only: {"row":[integer,integer],"modulus":integer at least 2}.'))
    tasks.append(dict(id='C2',slot='certificate',s=0,t=8,prompt='Four Boolean bits x0,x1,x2,x3. A move chooses i in {0,1,2}, flips xi, and simultaneously flips x3 iff both other bits among x0,x1,x2 are 1 before the move. Start 0000, target has only x3=1. Find a conserved Boolean polynomial. Return JSON only: {"poly":[integer monomial bitmasks]}. Monomial mask m evaluates to 1 iff (state & m)==m; sum means XOR.'))
    return tasks

def integer(x):return type(x) is int

def check(c,v):
    try:
        if not isinstance(v,dict):return False,'Expected a JSON object.'
        if c['slot']=='model':
            if not integer(v['start']) or v['start']!=c['start']:return False,f'Initial state must be {c["start"]}.'
            rules=v['moves'];n=c['n'];limit=1<<n
            if not isinstance(rules,list) or len(rules)>128:return False,'moves must be a list of at most 128 rules.'
            for r in rules:
                a,b,d=[r[k] for k in ('guard_mask','guard_value','xor_mask')]
                if not all(integer(z) and 0<=z<limit for z in (a,b,d)) or b&~a:return False,'A rule has invalid masks.'
            for x in range(limit):
                got={x^r['xor_mask'] for r in rules if x&r['guard_mask']==r['guard_value']};want=set(model_moves(c,x))
                if got!=want:return False,f'At concrete state {x}, missing successors {sorted(want-got)}, extra successors {sorted(got-want)}.'
            return True,'All concrete successor sets match.'
        if c['slot']=='conjecture':
            m=v['modulus'];a=v['minimum']
            if not integer(m) or not 1<=m<=32 or not isinstance(a,list) or len(a)!=m or not all(z is None or integer(z) and z>=0 and z%m==r for r,z in enumerate(a)):return False,'Invalid modulus or residue thresholds.'
            # Disjoint validation sizes from training, plus consistency on training data.
            ref=dp(c['moves'],160)
            for t in list(range(28,161))+list(range(28)):
                z=a[t%m];got=z is not None and t>=z
                if got!=ref[t]:return False,f'Counterexample t={t}: reachable is {ref[t]}, your prediction was {got}.'
            return True,'All validation sizes 0..160 match; not a proof of the unrestricted formula.'
        if c['id']=='C1':
            row=v['row'];q=v['modulus']
            if not isinstance(row,list) or len(row)!=2 or not all(integer(z) for z in row) or not integer(q) or q<2:return False,'Invalid row or modulus.'
            for a in c['moves']:
                if sum(x*y for x,y in zip(row,a))%q:return False,f'Breaking move {a}: residue changes.'
            if row[0]%q==0:return False,'Invariant gives the same residue at source and target.'
            return True,'All moves preserve residue; endpoints separated.'
        p=v['poly']
        if not isinstance(p,list) or not all(integer(x) and 0<=x<16 for x in p) or len(set(p))!=len(p):return False,'Invalid monomial list.'
        if poly_ev(p,c['s'])==poly_ev(p,c['t']):return False,'The candidate does not separate source and target.'
        for x in range(16):
            for i,y in poly_moves(x):
                if poly_ev(p,x)!=poly_ev(p,y):return False,f'Breaking transition: state {x}, choose i={i}, successor {y}.'
        return True,'All concrete transitions preserve the polynomial; endpoints separated.'
    except (KeyError,TypeError,ValueError,IndexError):return False,'Missing or malformed JSON fields.'

def selftest(tasks):
    for c in tasks:
        good=model_answer(c) if c['slot']=='model' else threshold_answer(c) if c['slot']=='conjecture' else {'row':[1,1],'modulus':3} if c['id']=='C1' else {'poly':[8,7]}
        assert check(c,good)[0],(c,good,check(c,good))
        bad={'start':c['start'],'moves':[]} if c['slot']=='model' else {'modulus':1,'minimum':[0]} if c['slot']=='conjecture' else {'row':[1,0],'modulus':3} if c['id']=='C1' else {'poly':[8]}
        assert not check(c,bad)[0]
        assert not check(c,{})[0]
    print('6 reference, 6 wrong, 6 malformed proposals: passed')

def lock():
    ts=cases();selftest(ts);data={'model':MODEL,'digest_prefix':EXPECTED_PREFIX,'digest_suffix':EXPECTED_SUFFIX,'settings':SETTINGS,'seeds':SEEDS,'tasks':ts,'max_calls':5,'contamination_note':'Synthetic control-only pilot, not original ISL protocol; novelty/training exclusion not proven.'}
    raw=json.dumps(data,indent=2,sort_keys=True).encode();(ROOT/'pilot_protocol.json').write_bytes(raw);(ROOT/'PILOT.sha256').write_text(hashlib.sha256(raw).hexdigest()+'  pilot_protocol.json\n'+hashlib.sha256(Path(__file__).read_bytes()).hexdigest()+'  feedback_pilot.py\n')
    print('Locked pilot prompts, settings and checker.')

def req(path,body=None):
    r=urllib.request.Request('http://127.0.0.1:11434'+path,None if body is None else json.dumps(body).encode(),{'Content-Type':'application/json'})
    with urllib.request.urlopen(r,timeout=180) as f:return json.load(f)

def run():
    for line in (ROOT/'PILOT.sha256').read_text().splitlines():
        h,f=line.split();assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==h,'Locked input changed'
    prot=json.loads((ROOT/'pilot_protocol.json').read_text());selftest(prot['tasks'])
    tags=req('/api/tags');matches=[v for v in tags['models'] if v.get('name')==MODEL or v.get('model')==MODEL]
    if not matches:raise SystemExit('Required local model is not installed; no calls made.')
    dig=matches[0].get('digest','')
    if not (dig.startswith(EXPECTED_PREFIX) and dig.endswith(EXPECTED_SUFFIX)):raise SystemExit('Model digest does not match N223 recorded abbreviated fingerprint; no calls made.')
    # Preserve actual model digest, timing and raw generation for audit; stop feedback arm at first success.
    log=ROOT/'pilot_generations.jsonl'
    if log.exists():raise SystemExit('Prior run exists; preserve it before starting a new run.')
    with log.open('x') as f:
        f.write(json.dumps({'metadata':{'model':matches[0],'version':req('/api/version'),'settings':SETTINGS,'seeds':SEEDS}})+'\n');f.flush()
        for task in prot['tasks']:
            for arm in ['baseline','feedback']:
                # No-feedback arm has independent calls, feedback arm gets exact checker output.
                history=''
                for r,seed in enumerate(SEEDS,1):
                    prompt=task['prompt']+(history if arm=='feedback' else '')
                    start=time.perf_counter_ns();resp=req('/api/generate',{'model':MODEL,'prompt':prompt,'stream':False,'format':'json','options':dict(SETTINGS,seed=seed)})
                    try:v=json.loads(resp['response']);ok,feedback=check(task,v)
                    except (json.JSONDecodeError,KeyError):ok,feedback=False,'Malformed JSON.'
                    row={'task':task['id'],'arm':arm,'round':r,'seed':seed,'ok':ok,'feedback':feedback,'prompt':prompt,'response':resp,'wall_ns':time.perf_counter_ns()-start};f.write(json.dumps(row)+'\n');f.flush()
                    if arm=='feedback':
                        if ok:break
                        history+='\nPrevious candidate: '+resp.get('response','')[:4096]+'\nVerifier: '+feedback+'\nRevise and return JSON only.'
    print('Completed local pilot. Raw generations and verifier feedback saved.')

def preflight():
    try:tags=req('/api/tags');print(json.dumps(tags))
    except (OSError,TimeoutError) as e:print('BLOCKED: local Ollama not reachable:',type(e).__name__);return 2
    return 0

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['lock','selftest','preflight','run']);a=p.parse_args()
    if a.command=='lock':lock()
    elif a.command=='selftest':selftest(cases())
    elif a.command=='preflight':sys.exit(preflight())
    else:run()
