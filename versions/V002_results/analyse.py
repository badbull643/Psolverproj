"""Replay and analyse the early-stopped V2 run. Standard library, original locked runner and recovery launcher required."""
import json, collections, pathlib, sys, hashlib
P=pathlib.Path(sys.argv[1]).resolve() if len(sys.argv)>1 else pathlib.Path('/mnt/data')
sys.path[:0]=[str(P/'constructive_feedback_v2'),str(P)]
import feedback_v2 as v
import resume_v2_recovery as recovery
prot=v.protocol(); h,meta=recovery.replay(P/'v2_recovered_generations.jsonl',prot);v.read_log(P/'v2_generations.jsonl',prot)
orig=(P/'v2_generations.jsonl').read_bytes(); rec=(P/'v2_recovered_generations.jsonl').read_bytes(); manifest=json.loads((P/'v2_recovery_manifest.json').read_text())
assert rec.startswith(orig) and hashlib.sha256(orig).hexdigest()==manifest['original_sha256'] and len(orig)==manifest['original_bytes'] and len(orig.splitlines())-1==manifest['original_rows']
assert v.sha(P/'resume_v2_recovery.py')==manifest['recovery_launcher_sha256'] and v.sha(P/'constructive_feedback_v2'/'protocol.json')==manifest['protocol_sha256']
rows=[json.loads(l) for l in rec.splitlines()[1:]]; tasks={c['id']:c for c in prot['tasks']};order=list(dict.fromkeys(x['task'] for x in prot['schedule']))
complete=[t for t in order if all(any(x['ok'] for x in h[t,a]) or len(h[t,a])==5 for a in v.ARMS)]
fields={'model':('start','moves'),'residue':('modulus','minimum'),'modular':('row','modulus'),'boolean':('poly',)}
def candidate(r):
    try:
        x=json.loads(r['response']['response']);return v.dump({k:x[k] for k in fields[tasks[r['task']]['kind']]})
    except (ValueError,KeyError,TypeError):return None
out=dict(status='early-stopped, outcome-dependent exploratory',integrity='original/recovery prefix, manifest hashes, locked schedule, prompts and checker decisions verified',completed_tasks=complete,unfinished=[t for t in order if t not in complete],recorded_attempts=len(rows),original_attempts=len(orig.splitlines())-1,normal_responses=sum(not x.get('status') for x in rows),successes=sum(x['ok'] for x in rows),repeat_aborts=sum(x.get('status')=='repeat_abort' for x in rows),done_reasons=dict(collections.Counter(str(x['response'].get('done_reason')) for x in rows)),wall_seconds=sum(x['wall_ns'] for x in rows)/1e9,verify_ms=sum(x['verify_ns'] for x in rows)/1e6,feedback_counts=dict(collections.Counter(x['feedback'] for x in rows)),arms={},per_task={})
for a in v.ARMS:
    r=[x for x in rows if x['task'] in complete and x['arm']==a]; n=[x for x in r if not x.get('status')];pairs=[(candidate(x),candidate(y)) for t in complete for x,y in zip(h[t,a],h[t,a][1:])];pairs=[(x,y) for x,y in pairs if x is not None and y is not None]
    out['arms'][a]=dict(solved=sum(any(x['ok'] for x in h[t,a]) for t in complete),attempts=len(r),repeat_aborts=len(r)-len(n),prompt_tokens=sum(x['response'].get('prompt_eval_count',0) for x in n),output_tokens=sum(x['response'].get('eval_count',0) for x in n),wall_seconds=sum(x['wall_ns'] for x in r)/1e9,comparable_adjacent_proposals=len(pairs),identical_adjacent_proposals=sum(x==y for x,y in pairs))
for t in order:out['per_task'][t]={a:dict(attempts=len(h[t,a]),solved=any(x['ok'] for x in h[t,a]),aborts=sum(x.get('status')=='repeat_abort' for x in h[t,a])) for a in v.ARMS}
c=collections.Counter()
for x in rows:
    if tasks[x['task']]['kind']!='residue':continue
    try: obj=json.loads(x['response']['response']);m=obj['modulus'];a=obj['minimum']
    except (KeyError,TypeError,ValueError):c['missing/malformed']+=1;continue
    if type(m)!=int or not 1<=m<=32:c['modulus range']+=1
    elif not isinstance(a,list) or len(a)!=m:c['length']+=1
    elif any(z is not None and (type(z)!=int or z<0 or z%m!=r) for r,z in enumerate(a)):c['residue congruence']+=1
    elif not v.dp(tasks[x['task']]['moves'],m)[m]:c['unreachable modulus']+=1
    else:c['semantic check reached']+=1
out['residue_first_failure']=dict(c)
print(json.dumps(out,indent=2))
