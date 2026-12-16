"""External data custody audit and structural proof rendering, no evaluator."""
import hashlib,json,pathlib,sys,zipfile,time
root=pathlib.Path(sys.argv[1]); ar=root/'v211_full_structure/archive/F3'
sys.path.insert(0,str(root/'v211_full_structure/strict_source'))
from psolve import base_objects as BO,proof_rules as Q,learned_dispatch as V,induce_core as I,definition_growth as D
from psolve.residual_unified import Meter
co=root/'v211_full_structure/cohort'; manifest=json.loads((co/'manifest.json').read_text())
source=root/'v211_full_structure/strict_source'; config=(root/'v211_full_structure/dev/config.json').read_bytes()
H=lambda b:hashlib.sha256(b).hexdigest()
canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
SOURCE='e492db8c63f846484743036f0d2a84ddc03db51d287b856cba4929e0dcbd2067'
COHORT=sys.argv[2]
IMAGE='sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016'
allow=(root/'v211_full_structure/audit/ALLOWLIST.json').read_bytes()
def j(z,n):return json.loads(z.read(n))
def checksum(z,n,closed=False):
    d={}
    for line in z.read(n).decode().splitlines():
        sha,f=line.split('  ',1);f=f.removeprefix('./')
        assert H(z.read(f))==sha,(n,f)
        d[f]=sha
    if closed:assert set(d)==set(z.namelist())-{n},(set(z.namelist())-set(d))
    return d
def log(z,n,cpname):
    last='0'*64;hashes=[last];events=[];paid=-1
    for ix,b in enumerate(z.read(n).splitlines()):
        row=json.loads(b);sha=row.pop('hash')
        assert row['index']==ix and row['prev']==last and H(canon(row))==sha,(n,ix)
        e=row['event']
        if 'paid' in e:assert e['paid']>=paid;paid=e['paid']
        events.append(e);last=sha;hashes.append(sha)
    cp=j(z,cpname)
    assert cp['log_events']<=len(events) and cp['log_hash']==hashes[cp['log_events']]
    assert events[0]['status']=='startup' and events[0]['derived_library_size']==0 and events[0]['initial_grammar_definitions']==0 and events[0]['initial_prior_knowledge'] is False
    return {'events':len(events),'checkpoint_events':cp['log_events'],'last_hash':last,'checkpoint_last_hash':cp['log_hash'],'terminal_checkpoint':cp['terminal'],'startup':events[0],'last_event':events[-1]},events
def render(wire):
    ns=wire['nodes'];r=wire['root'];assert r==len(ns)-1
    def atom(a):
        if a[0]=='none':return 'None'
        if a[0]=='fraction':return f'{a[1]}/{a[2]}'
        return repr(a[1])
    def show(i):
        k,a,c=ns[i]
        assert all(0<=x<i for x in c)
        if k in ('atom','symbol'):return atom(a) if k=='atom' else str(a[1])
        if k=='apply':return show(c[0])+'('+', '.join(map(show,c[1:]))+')'
        return k+'('+', '.join(map(show,c))+')'
    rows=[]
    def visit(i,addr=()):
        k,a,c=ns[i];assert k=='apply' and show(c[0])=='proof/step' and len(c)==5
        goal,rule,payload,kids=c[1:]
        assert ns[payload][0]=='tuple' and ns[kids][0]=='tuple'
        rows.append(dict(address=list(addr),goal=show(goal),rule=show(rule),payload=[show(x) for x in ns[payload][2]],children=len(ns[kids][2])))
        for k,child in enumerate(ns[kids][2]):visit(child,addr+(k,))
    visit(r);return rows
results={}
for case,e in sorted(manifest['cases'].items()):
    d={'case':case,'admitted':e['admitted'],'custody_pass':False}
    try:
        p=ar/f'f3-{case}-first-seal.zip';q=ar/f'f3-{case}-final.zip'
        assert p.is_file() and q.is_file(),'missing artifact'
        a=zipfile.ZipFile(p);b=zipfile.ZipFile(q)
        assert a.testzip() is None and b.testzip() is None
        d['artifact_sha256']={'first':H(p.read_bytes()),'final':H(q.read_bytes())}
        assert a.read('repository-commit.txt').decode().strip()==b.read('repository-commit.txt').decode().strip()==COHORT
        assert a.read('case.txt').decode().strip()==b.read('case.txt').decode().strip()==case
        assert a.read('mode.txt')==b.read('mode.txt')==b'primary\n'
        assert H(a.read('input.json'))==H(b.read('input.json'))==e['input_sha256']
        assert a.read('config.json')==b.read('config.json')==config
        assert a.read('actual-allowlist.json')==b.read('actual-allowlist.json')==allow
        assert a.read('mounted-inputs.sha256')==b.read('mounted-inputs.sha256')
        for name,sha in checksum(b,'evidence.sha256',True).items():pass
        assert a.read('first-seal.sha256')==b.read('first-seal.sha256')
        assert checksum(a,'first-seal.sha256')==checksum(b,'first-seal.sha256')
        for line in b.read('mounted-inputs.sha256').decode().splitlines():
            sha,n=line.split('  ',1)
            if n.startswith('source/'):assert sha==H((source/n.removeprefix('source/')).read_bytes()),n
            elif n=='worker-input/input.json':assert sha==e['input_sha256']
            elif n=='worker-input/config.json':assert sha==H(config)
            elif n=='probe-input/probe.py':assert sha==H((root/'v211_discovery/isolation/probe.py').read_bytes())
            else:raise AssertionError(n)
        probe=j(b,'probe/probe.json');assert len(probe)==15 and all(probe.values())
        d['isolation_probes']=len(probe)
        first=j(a,'sealed-first/result.json');final=j(b,'worker/result.json')
        assert final['identity']['source']==SOURCE and final['identity']['config']==H(canon(json.loads(config)))
        assert first['identity']==final['identity']
        for label in ('probe','first')+ (('resume',) if first['status']=='paused' else ()):
            before=j(b,label+'-before.json')[0];after=j(b,label+'-after.json')[0]
            h=before['HostConfig'];assert h['NetworkMode']=='none' and h['ReadonlyRootfs'] and h['CapDrop']==['ALL'] and h['IpcMode']=='none' and not h['Privileged']
            assert before['Config']['Image'].endswith('@'+IMAGE)
            assert {m['Destination']:m['RW'] for m in before['Mounts']}=={'/source':False,'/input':False,'/out':True}
            assert after['State']['ExitCode']==0 and not after['State']['OOMKilled']
        d['first_status']=first['status']; d['status']=final['status'];d['verified']=final['verified'];d['paid']=final.get('paid');d['replay_paid']=final.get('replay_paid');d['reason']=final.get('reason');d['elapsed_seconds']=final.get('elapsed_seconds');d['search']=final.get('search')
        if 'worker/events.jsonl' in b.namelist():
            l,ev=log(b,'worker/events.jsonl','worker/checkpoint.json');d['log']=l
            assert l['startup']['identity']==final['identity']
            assert l['startup']['derived_library_size']==0 and l['startup']['host_registry']==['proof-local-prepare']
            if 'sealed-first/events.jsonl' in a.namelist():
                pp,pev=log(a,'sealed-first/events.jsonl','sealed-first/checkpoint.json')
                assert b.read('worker/events.jsonl').startswith(a.read('sealed-first/events.jsonl'))
                assert pp['events']==pp['checkpoint_events']
            # Audit live acquisition independently, after the entire run.
            # These operations check explicit source proofs and exact syntax
            # expansions only, never search for a numerical solution.
            am=Meter(2**62,time.monotonic()+600);arena=BO.Arena();dispatch=V.Dispatch(arena,am)
            seen={};defs={};invoked=0;macro_count=0;solved=set();witnesses=set()
            def checked_origin(proof):
                g=BO.need(proof,'proof/step',4)[0]
                assert H(canon(arena.pack(g))) in solved,'source not previously settled'
                Q.replay(arena,am,g,proof)
            for item in ev:
                status=item['status']
                if status=='obligation_solved':solved.add(H(canon(item['goal'])))
                elif status=='admitted' and item.get('rule')=='exists-intro':witnesses.add((H(canon(item['goal'])),H(canon(item['payload']))))
                elif status=='acquired_capability':
                    origin=arena.unpack(item['entry']);r,e0,e1,key=BO.need(origin,'definition/program-origin',4)
                    n,head,goals,result=r.args;name=n.atom
                    assert name not in seen
                    body=arena.call('inferred/body',head,goals,result)
                    assert name=='acquired-'+H(canon(arena.pack(body)))[:20]
                    dispatch.admit(r)
                    for ep in (e0,e1):
                        g,steps,p=BO.need(ep,'trace/episode',3)
                        assert g is BO.need(p,'proof/step',4)[0]
                        checked_origin(p);I.rehearse(arena,r,ep.args)
                    seen[name]=item['paid']
                elif status=='acquired_grammar_definition':
                    origin=arena.unpack(item['entry'])
                    name,b,n,p0,p1=BO.need(origin,'definition/grammar-origin',5)
                    assert name.atom not in defs
                    for p in (p0,p1):checked_origin(p)
                    xs=tuple(p.args[0].args[0] for p in (p0,p1))
                    body,vectors=D.generalize(xs,am)
                    assert arena.value(b)==body and len(vectors)==n.atom
                    types=('N',)*n.atom
                    assert D.infer(body,types,{})=='N' and D.name_of(types,'N',body)==name.atom
                    for i,x in enumerate(xs):assert D.as_b(arena,body,tuple(v[i] for v in vectors)) is x
                    defs[name.atom]=body
                elif status=='grammar_definition_invoked':
                    name,args,expansion=BO.need(arena.unpack(item['invocation']),'grammar/invocation',3)
                    assert name.atom in defs and D.as_b(arena,defs[name.atom],args.args) is expansion
                    macro_count+=1
                elif status=='acquired_program_replayed':
                    assert item['name'] in seen and seen[item['name']]<=item['paid']
                    p=arena.unpack(item['proof']);Q.replay(arena,am,p.args[0],p);invoked+=1
            d['acquired_programs_logged']=len(seen);d['acquired_program_invocations_logged']=invoked
            d['grammar_definitions_logged']=len(defs);d['grammar_invocations_logged']=macro_count
            if final['status']=='certified_claim':
                assert final['verified'] and l['terminal_checkpoint'] and l['events']==l['checkpoint_events'] and l['last_event']['status']=='replayed_candidate'
                d['proof_tree']=render(final['certificate']);d['certificate_sha256']=H(canon(final['certificate']))
                # Display-only provenance: selected root inference and exact candidate witness syntax
                root_step=d['proof_tree'][0]
                d['root_inference']=root_step
                p=arena.unpack(final['certificate']);g,rule,payload,children=BO.need(p,'proof/step',4)
                Q.replay(arena,am,g,p)
                assert rule.atom=='exists-intro'
                d['matching_admitted_existential_candidate']=(H(canon(arena.pack(g))),H(canon(arena.pack(payload)))) in witnesses
                assert d['matching_admitted_existential_candidate']
            else:assert not final['verified']
        if final.get('paid') is not None:assert final['paid']<=json.loads(config)['paid_cap']
        d['custody_pass']=True
    except Exception as ex:d['custody_error']=repr(ex)
    results[case]=d
(ar/'custody-audit.json').write_text(json.dumps(results,sort_keys=True,indent=2)+'\n')
for k,v in results.items():print(k,json.dumps({kk:v.get(kk) for kk in ('custody_pass','status','verified','paid','replay_paid','reason','elapsed_seconds','root_inference','custody_error')},ensure_ascii=False))
