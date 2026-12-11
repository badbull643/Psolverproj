"""Offline reference tests. No calls to Ollama; fake log fixtures are temporary only."""
import collections,json,tempfile
from pathlib import Path
import feedback_v2 as f

def independent_model(c,x):
    bits=[(x>>i)&1 for i in range(c['n'])];out=set();id=c['id']
    if id=='M3':pairs=[(i,i+1) for i in range(2)]
    elif id=='M4':pairs=[(i,i+2) for i in range(3)]
    elif id=='M5':pairs=[(i,(i-1)%4) for i in range(4)]
    else:
        for i in range(2):
            if bits[i:i+3]==[1,1,0]:out.add(x+2**(i+2))
        return out
    for i,j in pairs:
        allowed=(bits[i]!=bits[j] if id=='M3' else bits[i]==bits[j] if id=='M4' else (bits[i],bits[j])==(1,0))
        if allowed:
            b=bits[:];b[i]=1-b[i];b[j]=1-b[j];out.add(sum(a*2**k for k,a in enumerate(b)))
    return out

def run_tests():
    prot=f.protocol();assert prot==json.loads(json.dumps(f.make_protocol()));tasks=prot['tasks'];by={c['id']:c for c in tasks};cnt=collections.Counter()
    for c in tasks:
        a=f.solve(c);assert f.check(c,a)[0];cnt['reference proposals']+=1
        for bad in [{},[],None,{'answer':a}]:assert not f.check(c,bad)[0];cnt['malformed proposals']+=1
        k=c['kind']
        if k=='model':
            bad={'start':c['start'],'moves':[]}
            for x in range(1<<c['n']):assert f.model_successors(c,x)==independent_model(c,x);cnt['independent concrete state checks']+=1
            corrupt=json.loads(json.dumps(a));corrupt['moves'][0]['xor_mask']=1<<c['n'];assert not f.check(c,corrupt)[0];cnt['extra invalid masks']+=1
        elif k=='residue':
            bad={'modulus':1,'minimum':[0]}
            for m in range(1,33):
                # Every shortest residue path is simple, so a minimal reachable value <= (m-1)*max(moves).
                bound=(m-1)*max(c['moves']);b=f.dp(c['moves'],max(bound,m));expected=[next((t for t in range(r,bound+1,m) if b[t]),None) for r in range(m)]
                assert f.thresholds(c['moves'],m)==expected;cnt['independent residue table checks']+=1
                proposed={'modulus':m,'minimum':expected};assert f.check(c,proposed)[0]==b[m];cnt['alternative modulus acceptance checks']+=1
                if b[m]:
                    for r,z in enumerate(expected):
                        if z is None:continue
                        altered=expected[:];altered[r]=z+m
                        assert not f.check(c,{'modulus':m,'minimum':altered})[0];cnt['corrupt residue entries rejected']+=1
                    # Independent DP beyond the shortest-path bound.
                    truth=f.dp(c['moves'],bound+2*m+10)
                    for t,v in enumerate(truth):assert v==(expected[t%m] is not None and t>=expected[t%m]);cnt['residue predictions checked']+=1
        elif k=='modular':bad={'row':[0,0],'modulus':2}
        else:
            bad={'poly':[]};p=a['poly'];n=c['n']
            for x in range(1<<n):
                # Independent transition bit-list calculation and polynomial evaluation by products.
                bits=[(x>>i)&1 for i in range(n)]
                def ev(b):return sum(all(b[j] for j in range(n) if m>>j&1) for m in p)%2
                for i,y in f.bool_moves(c,x):
                    b=bits[:];b[i]^=1
                    if all(bits[j] for j in c['terms'] if j!=i):b[-1]^=1
                    assert y==sum(z<<j for j,z in enumerate(b));assert ev(bits)==ev(b);cnt['independent Boolean transitions']+=1
        ok,short,long=f.check(c,bad);assert not ok and short and long;cnt['incorrect proposals rejected']+=1
        # Prompt isolation: D and F same initial prompt; independent arms never see history.
        fixture={'response':{'response':'TEST_PREVIOUS'},'feedback':'TEST_ORDINARY','constructive':'TEST_CONSTRAINT'}
        assert f.prompt_for(c,'D',[])==f.prompt_for(c,'F',[])==f.prompt_for(c,'C',[])
        assert f.prompt_for(c,'A',[])==f.prompt_for(c,'B',[])
        for arm in ['A','C']:assert 'TEST_PREVIOUS' not in f.prompt_for(c,arm,[fixture])
        for arm in ['B','F']:assert 'TEST_ORDINARY' in f.prompt_for(c,arm,[fixture]) and 'TEST_CONSTRAINT' not in f.prompt_for(c,arm,[fixture])
        assert 'TEST_CONSTRAINT' in f.prompt_for(c,'D',[fixture]) and 'TEST_ORDINARY' not in f.prompt_for(c,'D',[fixture]);cnt['prompt isolation checks']+=1
    # Synthetic fixture exercises replay and stop-at-success rules, never stored as experiment data.
    meta={'protocol_sha256':f.sha(f.ROOT/'protocol.json'),'runner_sha256':f.sha(Path(f.__file__)),'model':{'digest':f.DIGEST},'settings':f.SETTINGS,'version':{'fixture':True}}
    hist=collections.defaultdict(list);rows=[{'metadata':meta}]
    for spec in prot['schedule']:
        prior=hist[spec['task'],spec['arm']]
        if any(r['ok'] for r in prior):continue
        c=by[spec['task']];raw=f.dump(f.solve(c) if spec['round']==2 else {});ok,feedback,constructive=f.evaluate(c,raw)
        r=dict(spec,prompt=f.prompt_for(c,spec['arm'],prior),response={'response':raw,'done':True},ok=ok,feedback=feedback,constructive=constructive,wall_ns=0,verify_ns=0);rows.append(r);prior.append(r)
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/'fixture.jsonl';p.write_text('\n'.join(f.dump(r) for r in rows)+'\n');h,_=f.read_log(p,prot,True);assert len(h)==60 and all(len(r)==2 for r in h.values());cnt['fixture replay rows']=len(rows)-1
        p.write_text('\n'.join(f.dump(r) for r in rows[:19])+'\n');h,_=f.read_log(p,prot);assert sum(map(len,h.values()))==18;cnt['partial resume fixture rows']=18
        try:f.read_log(p,prot,True)
        except ValueError:cnt['incomplete summary rejected']+=1
        else:raise AssertionError('incomplete accepted')
        rows[1]['ok']=not rows[1]['ok'];p.write_text('\n'.join(f.dump(r) for r in rows)+'\n')
        try:f.read_log(p,prot,True)
        except AssertionError:cnt['tampered verdict rejected']+=1
        else:raise AssertionError('tampered accepted')
    print(json.dumps(dict(cnt),indent=2));print('OFFLINE SELFTEST PASSED (no model inference)')
if __name__=='__main__':run_tests()
