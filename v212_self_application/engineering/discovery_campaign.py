"""CP35 external, precommitted discovery campaign controller.

No reference answers, library or callbacks are accepted by the worker.
An independent custodian supplies private literal problems, a salted
reference commitment, and reviewed immutable Linux runtime image.
"""
import argparse,hashlib,json,os,re,subprocess,sys
from pathlib import Path
from collections import Counter
import candidate_readiness as CR

ROOT=Path(__file__).resolve().parents[1]
FREEZE=ROOT/'protocol'/'CP35_CANDIDATE.json'
FREEZE_SHA='13292fa1790e833f614cc60c18af51aa19e97978b88fe62398ed85412c724e9a'
SCHEMA='psolver-discovery-campaign-1'
TOOLING=('engineering/candidate_readiness.py','engineering/discovery_campaign.py','engineering/campaign_replay.py',
         'engineering/campaign_score.py','engineering/build_runtime_image.py','docs/CP35_DISCOVERY_PROTOCOL.md',
         'protocol/CP35_CANDIDATE.json','protocol/CP35_INPUT_TEMPLATE.json')
def tooling_sha():
    return CR.sha(CR.canonical({name:CR.sha((ROOT/name).read_bytes()) for name in TOOLING}))

def require(cond,msg):
    if not cond:raise ValueError(msg)
def hex64(s):return type(s) is str and re.fullmatch('[0-9a-f]{64}',s) is not None
def freeze():
    raw=FREEZE.read_bytes();f=json.loads(raw)
    require(CR.sha(raw)==FREEZE_SHA and f['schema']=='psolver-discovery-freeze-1','unfrozen protocol')
    require(CR.source_inventory(CR.SOURCE)==f['source_files'] and CR.sha(CR.canonical(f['source_files']))==f['source_sha256'],'source differs from published CP34')
    return f

def validate_plan(data,f):
    sys.path.insert(0,str(CR.SOURCE))
    from psolve import mission as M,base_engine as B,base_objects as O,worker,curriculum as CU
    require(type(data) is dict and set(data)=={'schema','cold','curriculum'} and data['schema']=='psolver-discovery-input-1','private campaign input schema')
    cold=data['cold'];curr=data['curriculum']
    require(type(cold) is list and len(cold)==f['cold_count'],'cold count')
    require(type(curr) is dict and curr.get('branch_paid_cap')==f['branch_paid_cap'] and curr.get('branch_steps')==f['branch_steps'],'curriculum frozen budget')
    a=O.Arena();CU.plan(a,curr)
    require(Counter(x['role'] for x in curr['tasks'])==f['curriculum_roles'],'curriculum partition counts')
    seen=set()
    for raw in cold+[x['mission'] for x in curr['tasks']]:
        d=M.normalize(raw);require(d['kind']=='evaluate','only closed literal claims')
        t=B.mission_task(a,d);x,p=O.need(t,'task/evaluate',2);g=B.freeze_params(a,x,a.value(p))
        require(worker.claimable(g) and g not in seen,'duplicate or outside-format original claim')
        seen.add(g)
    return cold,curr

def case_ids(f):
    return ['cold-%02d'%(i+1) for i in range(f['cold_count'])]+['curriculum']

def prepare(root,private_plan,runtime,runtime_sha,reference_sha):
    f=freeze();require(hex64(runtime_sha) and hex64(reference_sha),'commitments must be SHA-256 hex')
    CR.check_runtime(runtime,runtime_sha)
    cold,curr=validate_plan(CR.read(private_plan),f)
    root.mkdir(parents=True,exist_ok=False);cases=root/'cases';cases.mkdir()
    entries=[]
    for case,data in zip(case_ids(f),cold+[curr]):
        mode='curriculum' if case=='curriculum' else 'cold';cfg=f[mode+'_config']
        # Input and config are copied into a clean staged source directory;
        # only those files and the strict package are mounted for execution.
        inp=root/'prepare-input.json';cfgfile=root/'prepare-config.json'
        CR.save(inp,data);CR.save(cfgfile,cfg)
        try:digest=CR.prepare(cases/case,inp,cfgfile,mode=mode)
        finally:inp.unlink();cfgfile.unlink()
        entries.append(dict(case=case,stage_manifest_sha256=digest))
    manifest=dict(schema=SCHEMA,freeze_sha256=FREEZE_SHA,tooling_sha256=tooling_sha(),source_sha256=f['source_sha256'],
                  runtime_sha256=runtime_sha,reference_commitment_sha256=reference_sha,cases=entries)
    CR.save(root/'campaign.json',manifest)
    return CR.sha((root/'campaign.json').read_bytes())

def check(root,expected):
    f=freeze();raw=(root/'campaign.json').read_bytes()
    require(hex64(expected) and CR.sha(raw)==expected,'campaign manifest not committed')
    m=json.loads(raw)
    require(set(m)=={'schema','freeze_sha256','tooling_sha256','source_sha256','runtime_sha256','reference_commitment_sha256','cases'} and m['schema']==SCHEMA and m['freeze_sha256']==FREEZE_SHA and m['tooling_sha256']==tooling_sha() and m['source_sha256']==f['source_sha256'] and hex64(m['runtime_sha256']) and hex64(m['reference_commitment_sha256']),'campaign commitments')
    require([x['case'] for x in m['cases']]==case_ids(f),'campaign case sequence')
    cases=root/'cases'
    require(not root.is_symlink() and not cases.is_symlink() and set(x.name for x in cases.iterdir())==set(case_ids(f)), 'campaign stage inventory')
    data=[]
    for x in m['cases']:
        require(set(x)=={'case','stage_manifest_sha256'} and hex64(x['stage_manifest_sha256']),'case commitment')
        stage=cases/x['case'];require(not stage.is_symlink(),'foreign stage')
        s=CR.check(stage,x['stage_manifest_sha256'])
        curr=x['case']=='curriculum';mode='curriculum' if curr else 'cold'
        require(s['source_files']==f['source_files'] and s['identity']['source']==f['source_sha256'] and s['condition']==('empty-start-curriculum-with-paired-transfer' if curr else 'fresh-cold-math-library-empty'),'stage condition/source')
        require(CR.read(stage/'config.json')==f[mode+'_config'],'stage config')
        data.append(CR.read(stage/'input.json'))
    validate_plan(dict(schema='psolver-discovery-input-1',cold=data[:-1],curriculum=data[-1]),f)
    return m

def launch(root,expected,out,runtime,ack):
    require(ack,'independent custody acknowledgement required')
    m=check(root,expected);CR.check_runtime(runtime,m['runtime_sha256'])
    out.mkdir(parents=True,exist_ok=False);rows=[];blocked=False
    # Record every slot even if earlier isolation failed; no retries.
    for row in m['cases']:
        case=row['case'];stage=root/'cases'/case;dest=out/case
        status='not-run-after-isolation-block';reason=None
        if not blocked:
            try:
                # Recheck every case and all commitments before exposure.
                check(root,expected)
                CR.launch(stage,row['stage_manifest_sha256'],dest,True,runtime,m['runtime_sha256'])
                status='worker-exited'
            except (ValueError,RuntimeError,OSError,subprocess.SubprocessError) as exc:
                reason=str(exc);status='execution-error-retained' if dest.exists() else 'isolation-or-custody-blocked'
                if not dest.exists():blocked=True
        rows.append(dict(case=case,disposition=status,reason=reason))
        CR.save(out/'campaign-execution.json',dict(campaign_sha256=expected,cases=rows))
    return rows

def replay_case(stage,expected,out,limits):
    CR.check(stage,expected)
    # A separate fresh verifier process reads only staged source and
    # output. Never run code supplied in the plan, log, or references.
    script=ROOT/'engineering'/'campaign_replay.py'
    r=subprocess.run([sys.executable,'-I','-B','-S',str(script),str(stage.resolve()),str(out.resolve()),json.dumps(limits)],
                     capture_output=True,text=True,stdin=subprocess.DEVNULL,env={'PATH':'/usr/bin:/bin'},timeout=limits['wall_seconds']+20)
    if r.returncode!=0:raise ValueError('external replay failed: '+r.stderr[-2000:])
    return json.loads(r.stdout)

def artifacts(out):
    rows={}
    if not out.is_dir():return rows
    require(not out.is_symlink(),'foreign output directory')
    for p in sorted(out.rglob('*')):
        require(not p.is_symlink() and (p.is_dir() or p.is_file()),'foreign output artifact')
        if p.is_file():
            h=hashlib.sha256()
            with p.open('rb') as fp:
                for chunk in iter(lambda:fp.read(1048576),b''):h.update(chunk)
            rows[p.relative_to(out).as_posix()]=h.hexdigest()
    return rows

def verify(root,expected,out,report):
    m=check(root,expected);f=freeze()
    require(not report.exists() and out.resolve() not in report.resolve().parents,'write audit outside retained outputs')
    execution=CR.read(out/'campaign-execution.json')
    require(execution['campaign_sha256']==expected and [x['case'] for x in execution['cases']]==case_ids(f),'execution manifest incomplete')
    before=artifacts(out);rows=[]
    for committed,execution_row in zip(m['cases'],execution['cases']):
        case=committed['case'];d=out/case;probe=out/(case+'-probe')/'probe.json'
        row=dict(execution_row)
        try:
            if row['disposition']=='worker-exited':
                run=CR.read(d/'launcher.json');pr=CR.read(probe)
                require(run['returncode']==0 and pr['returncode']==0 and pr['status']=='passed' and pr['stdout'].strip()=='candidate isolation smoke probes passed','missing successful isolation')
                for receipt in (run,pr):
                    require(receipt['manifest_sha256']==committed['stage_manifest_sha256'] and receipt['runtime_sha256']==m['runtime_sha256'],'foreign launch/probe receipt')
                row['replay']=replay_case(root/'cases'/case,committed['stage_manifest_sha256'],d,f['verifier'])
            else:row['replay']=dict(status='not-replayed-retained')
        except (ValueError,OSError,subprocess.SubprocessError,KeyError) as exc:row['replay']=dict(status='verification-error-retained',reason=str(exc))
        rows.append(row)
    require(before==artifacts(out),'outputs changed during independent replay')
    result=dict(schema='psolver-discovery-campaign-audit-1',campaign_sha256=expected,artifacts=before,cases=rows,
                independent_mathematical_assessment_pending=True,autonomous_discovery_established=False)
    CR.save(report,result);return result

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
    a=sub.add_parser('freeze');a=sub.add_parser('prepare');a.add_argument('root',type=Path);a.add_argument('private_plan',type=Path);a.add_argument('runtime',type=Path);a.add_argument('runtime_sha256');a.add_argument('reference_commitment_sha256')
    for action in ('check','launch','verify'):
        a=sub.add_parser(action);a.add_argument('root',type=Path);a.add_argument('campaign_sha256')
        if action!='check':a.add_argument('out',type=Path)
        if action=='launch':a.add_argument('runtime',type=Path);a.add_argument('--ack-independent-custody',action='store_true')
        if action=='verify':a.add_argument('report',type=Path)
    a=p.parse_args()
    if a.action=='freeze':print(json.dumps(dict(freeze_sha256=FREEZE_SHA,tooling_sha256=tooling_sha(),source_sha256=freeze()['source_sha256'])))
    elif a.action=='prepare':print(prepare(a.root,a.private_plan,a.runtime,a.runtime_sha256,a.reference_commitment_sha256))
    elif a.action=='check':print(json.dumps(check(a.root,a.campaign_sha256),indent=2))
    elif a.action=='launch':print(json.dumps(launch(a.root,a.campaign_sha256,a.out,a.runtime,a.ack_independent_custody),indent=2))
    else:print(json.dumps(verify(a.root,a.campaign_sha256,a.out,a.report),indent=2))
if __name__=='__main__':main()
