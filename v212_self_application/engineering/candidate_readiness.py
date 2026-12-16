"""CP29 external custody-preparation CLI. Not imported by the strict engine.

An independent custodian must choose unseen literal missions and commit the
manifest *before* launch. No expected result is accepted by this interface.
No unsandboxed launch fallback. This is a preparation harness, not a claim
that the deployment host or the independent evaluation has been certified.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import stat

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'strict_source'
SCHEMA='psolver-candidate-manifest-1'
PYTHON='/usr/bin/python3'
START="import sys,runpy;sys.path.insert(0,'/candidate');runpy.run_module('psolve.worker',run_name='__main__')"


def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def sha(data):return hashlib.sha256(data).hexdigest()
def read(path):return json.loads(path.read_bytes())
def save(path,data):path.write_bytes(canonical(data)+b'\n')


def source_inventory(source):
    p=source/'psolve'
    if source.is_symlink() or p.is_symlink() or not p.is_dir():raise ValueError('strict source root')
    files={}
    for f in sorted(p.glob('*.py')):
        if f.is_symlink() or not f.is_file():raise ValueError('nonregular strict source')
        files[f.name]=sha(f.read_bytes())
    if not files or '__init__.py' not in files:raise ValueError('missing strict package')
    return files


def prepare(stage,input_path,config_path,mode="cold"):
    # Use the actual strict data parser and config validator, not a separate
    # evaluator. Never accept a reference/solution file or arbitrary module.
    sys.path.insert(0,str(SOURCE))
    from psolve import mission,worker
    raw=input_path.read_bytes();cfg=config_path.read_bytes()
    c=worker.valid_config(json.loads(cfg));data=json.loads(raw)
    if mode=='cold':
        mission_data=mission.normalize(data)
        if mission_data['kind']!='evaluate':raise ValueError('candidate root must be evaluate')
        condition='fresh-cold-math-library-empty'
    elif mode=='curriculum':
        from psolve import curriculum as CU,base_objects as O
        CU.plan(O.Arena(),data)
        mission_data=data
        condition='empty-start-curriculum-with-paired-transfer'
    else:raise ValueError('unsupported candidate mode')
    files=source_inventory(SOURCE)
    stage.mkdir(parents=True,exist_ok=False)
    dest=stage/'source'/'psolve';dest.mkdir(parents=True)
    for name in files:shutil.copyfile(SOURCE/'psolve'/name,dest/name)
    if source_inventory(stage/'source')!=files:raise ValueError('source changed during staging')
    (stage/'input.json').write_bytes(raw);(stage/'config.json').write_bytes(cfg)
    m=dict(schema=SCHEMA,source_files=files,identity=dict(source=sha(canonical(files)),
           input=worker.digest(mission_data),config=worker.digest(c)),
           input_sha256=sha(raw),config_sha256=sha(cfg),
           limits={k:c[k] for k in ('paid_cap','wall_seconds','memory_bytes')},
           condition=condition,primary_discovery=False)
    save(stage/'manifest.json',m)
    return sha((stage/'manifest.json').read_bytes())


def check(stage,expected):
    raw=(stage/'manifest.json').read_bytes()
    if sha(raw)!=expected:raise ValueError('uncommitted or altered manifest')
    m=json.loads(raw)
    if m['schema']!=SCHEMA or m['condition'] not in ('fresh-cold-math-library-empty','empty-start-curriculum-with-paired-transfer'):raise ValueError('manifest schema/condition')
    if source_inventory(stage/'source')!=m['source_files'] or sha(canonical(m['source_files']))!=m['identity']['source']:
        raise ValueError('candidate source changed')
    # Reject hidden extra files or directory trees in the staged package.
    allowed={Path('psolve')/n for n in m['source_files']}
    present={p.relative_to(stage/'source') for p in (stage/'source').rglob('*') if p.is_file() or p.is_symlink()}
    if allowed!=present or {p.relative_to(stage/'source') for p in (stage/'source').rglob('*') if p.is_dir()}!={Path('psolve')}:raise ValueError('extra staged source')
    for name in ('input','config'):
        f=stage/(name+'.json')
        if f.is_symlink() or sha(f.read_bytes())!=m[name+'_sha256']:raise ValueError('candidate '+name+' changed')
    return m


# The independent custodian supplies a minimal, inspected runtime root (not
# a host filesystem or archive). Its digest is committed with the candidate,
# before the probe. Mountpoints must be prepared inside the read-only image.
MOUNT_DIRS=('candidate','mission','out','proc','dev','tmp')
RUNTIME_TOP={'usr','lib','lib64','bin',*MOUNT_DIRS}

def runtime_identity(root):
    if root.is_symlink() or not root.is_dir():raise ValueError('runtime root')
    if {p.name for p in root.iterdir()}-RUNTIME_TOP:raise ValueError('unexpected runtime top-level entry')
    for name in MOUNT_DIRS:
        p=root/name
        if p.is_symlink() or not p.is_dir():raise ValueError('runtime mountpoint '+name)
        if name=='mission':
            if {x.name for x in p.iterdir()}!={'input.json','config.json'} or any(x.is_symlink() or not x.is_file() or x.stat().st_size for x in p.iterdir()):
                raise ValueError('runtime mission placeholders')
        elif any(p.iterdir()):raise ValueError('runtime mountpoint not empty')
    rows={}
    for p in sorted(root.rglob('*')):
        rel=p.relative_to(root).as_posix();mode=p.lstat().st_mode
        if mode&(stat.S_ISUID|stat.S_ISGID):raise ValueError('privileged runtime entry')
        if stat.S_ISLNK(mode):row=['link',os.readlink(p)]
        elif stat.S_ISREG(mode):row=['file',stat.S_IMODE(mode),sha(p.read_bytes())]
        elif stat.S_ISDIR(mode):row=['dir',stat.S_IMODE(mode)]
        else:raise ValueError('nonregular runtime entry')
        rows[rel]=row
    if 'usr/bin/python3' not in rows:raise ValueError('runtime Python absent')
    return dict(schema='psolver-runtime-image-1',sha256=sha(canonical(rows)),entries=rows)

def check_runtime(root,expected):
    if root is None or expected is None:raise RuntimeError('committed minimal runtime image required')
    info=runtime_identity(root)
    if info['sha256']!=expected:raise ValueError('runtime image changed or not committed')
    return info


def sandbox(stage,out,runtime=None):
    bwrap=shutil.which('bwrap')
    if not bwrap or (runtime is None and not Path(PYTHON).is_file()):raise RuntimeError('required isolation executable unavailable')
    mounts=['--ro-bind',str(runtime.resolve()),'/'] if runtime is not None else ['--ro-bind','/usr','/usr','--ro-bind','/lib','/lib','--ro-bind','/lib64','/lib64']
    cmd=[bwrap,'--unshare-all','--die-with-parent','--new-session','--cap-drop','ALL',
         '--clearenv','--setenv','PATH','/usr/bin:/bin','--setenv','LC_ALL','C',
         *mounts,
         '--proc','/proc','--dev','/dev','--tmpfs','/tmp','--dir','/mission',
         '--ro-bind',str((stage/'source').resolve()),'/candidate',
         '--ro-bind',str((stage/'input.json').resolve()),'/mission/input.json',
         '--ro-bind',str((stage/'config.json').resolve()),'/mission/config.json',
         '--bind',str(out.resolve()),'/out','--chdir','/out',PYTHON,'-I','-B','-S','-c']
    return cmd


# Same mounts/command isolation as launch; no secret or reference is mounted.
PROBE=r"""
import os, pathlib, socket
from pathlib import Path
for name in ('/candidate/psolve/worker.py','/mission/input.json','/mission/config.json'):
    try:
        with open(name,'ab'): pass
    except OSError: pass
    else: raise RuntimeError('read-only mount probe failed: '+name)
for name in ('/home','/root','/workspace','/run/secrets','/reference','/answers'):
    if Path(name).exists():raise RuntimeError('unexpected external mount: '+name)
if set(n for _,n in socket.if_nameindex())-{'lo'}:raise RuntimeError('network interface exposed')
if os.environ.get('PYTHONPATH') or os.environ.get('HOME'):raise RuntimeError('inherited environment')
# Namespace identities are compared to the actual launcher process,
# including PID and network namespaces. No host mounts are imported.
for ns,outer in HOST_NAMESPACES.items():
    if os.readlink('/proc/self/ns/'+ns)==outer:raise RuntimeError('shared namespace: '+ns)
status=Path('/proc/self/status').read_text()
if any(int(line.split()[1],16)!=0 for line in status.splitlines() if line.startswith(('CapEff:','CapPrm:','CapAmb:'))):raise RuntimeError('effective privilege exposed')
p=Path('/out/probe.txt');p.write_text('ok');p.unlink()
print('candidate isolation smoke probes passed')
"""


def probe(stage,expected,out,runtime=None,runtime_sha=None):
    check(stage,expected)
    if runtime is not None or runtime_sha is not None:check_runtime(runtime,runtime_sha)
    out.mkdir(parents=True,exist_ok=False)
    namespaces={n:os.readlink('/proc/self/ns/'+n) for n in ('net','mnt','pid','ipc','uts')}
    code='HOST_NAMESPACES='+repr(namespaces)+'\n'+PROBE
    r=subprocess.run(sandbox(stage,out,runtime)+[code],capture_output=True,text=True,timeout=20,
                     stdin=subprocess.DEVNULL,env={'PATH':'/usr/bin:/bin'})
    save(out/'probe.json',dict(status='passed' if r.returncode==0 else 'blocked',returncode=r.returncode,
                               stdout=r.stdout,stderr=r.stderr,manifest_sha256=expected,runtime_sha256=runtime_sha))
    if runtime is not None:check_runtime(runtime,runtime_sha)
    return r.returncode==0


def launch(stage,expected,out,ack,runtime=None,runtime_sha=None):
    if not ack:raise ValueError('independent custodian acknowledgement required')
    m=check(stage,expected)
    if out.exists():raise ValueError('fresh output directory required')
    # CP30 requires a precommitted image for any primary launch. A host
    # mount probe is still available for disclosed diagnostics only.
    check_runtime(runtime,runtime_sha)
    # Probe for this exact staged candidate immediately before the run.
    if not probe(stage,expected,out.with_name(out.name+'-probe'),runtime,runtime_sha):
        raise RuntimeError('isolation probe blocked; no mission executed')
    m=check(stage,expected);check_runtime(runtime,runtime_sha);out.mkdir(parents=True,exist_ok=False)
    code=START if m['condition']=='fresh-cold-math-library-empty' else START.replace('psolve.worker','psolve.curriculum_worker')
    cmd=sandbox(stage,out,runtime)+[code,'--input','/mission/input.json','--config','/mission/config.json','--directory','/out']
    try:
        r=subprocess.run(cmd,stdin=subprocess.DEVNULL,capture_output=True,text=True,
                         timeout=m['limits']['wall_seconds']+30,env={'PATH':'/usr/bin:/bin'})
        save(out/'launcher.json',dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,manifest_sha256=expected,runtime_sha256=runtime_sha))
        if r.returncode!=0:raise RuntimeError('isolated worker failed; evidence retained')
    except subprocess.TimeoutExpired:
        save(out/'launcher.json',dict(status='watchdog-bound',manifest_sha256=expected,runtime_sha256=runtime_sha))
        raise RuntimeError('isolated watchdog exhausted; evidence retained')
    check(stage,expected);check_runtime(runtime,runtime_sha)


# External process, original input, same frozen declared proof kernel,
# separate meter and arena. No expected mathematical answers.
REPLAY=r"""
import sys,json,time,pathlib
sys.path.insert(0,sys.argv[1])
from psolve import worker,mission,base_engine,base_objects,residual_unified
stage=pathlib.Path(sys.argv[2]);out=pathlib.Path(sys.argv[3])
m=json.loads((stage/'manifest.json').read_bytes());r=json.loads((out/'result.json').read_bytes())
d=mission.normalize(json.loads((stage/'input.json').read_bytes()));c=worker.valid_config(json.loads((stage/'config.json').read_bytes()))
expected=dict(source=worker.source_hash(),input=worker.digest(d),config=worker.digest(c))
if expected!=m['identity'] or r['identity']!=expected:raise ValueError('result identity')
if 'paid' in r and (not 0<=r['paid']<=c['paid_cap'] or sum(r.get('counts',{}).values())!=r['paid']):raise ValueError('resource ledger')
h,n=worker.log_scan(out/'events.jsonl')
events=[json.loads(line)['event'] for line in (out/'events.jsonl').read_text().splitlines()] if (out/'events.jsonl').exists() else []
starts=[z for z in events if z['status']=='startup']
if starts:
    if len(starts)!=1 or starts[0]['identity']!=expected:raise ValueError('startup identity')
    for k in ('derived_library_size','initial_grammar_definitions','initial_recursive_programs','initial_task_fragments','initial_fragment_sources','initial_service_contracts'):
        if starts[0][k]!=0:raise ValueError('nonempty initial library')
    if starts[0]['initial_prior_knowledge'] or starts[0]['host_registry']!=['proof-local-prepare']:raise ValueError('startup boundary')
if r['status']=='certified_claim':
    if not starts or not r.get('verified') or not r.get('answer') is True:raise ValueError('claim result envelope')
    cp=json.loads((out/'checkpoint.json').read_bytes())
    if cp['identity']!=expected or not cp['terminal'] or (cp['log_hash'],cp['log_events'])!=(h,n) or cp['paid']!=r['paid'] or cp['counts']!=r['counts']:raise ValueError('terminal claim custody')
    meter=residual_unified.Meter(c['paid_cap'],time.monotonic()+c['wall_seconds'])
    a=base_objects.Arena(meter);t=base_engine.mission_task(a,d)
    x,p=base_objects.need(t,'task/evaluate',2);goal=base_engine.freeze_params(a,x,a.value(p))
    if not worker.replay_claim(a,meter,goal,a.unpack(r['certificate'])):raise ValueError('independent claim replay failed')
    print(json.dumps(dict(status='replayed_claim',replay_paid=meter.paid,log_hash=h,log_events=n)))
else:
    if r.get('verified') or 'certificate' in r:raise ValueError('nonclaim carries certificate')
    print(json.dumps(dict(status='no_certified_claim',worker_status=r['status'],log_hash=h,log_events=n)))
"""


def verify(stage,expected,out):
    if check(stage,expected)['condition']!='fresh-cold-math-library-empty':raise ValueError('use campaign verifier for curriculum')
    # Not the worker process; the checker is the same source-bound kernel.
    # No independent mathematical reference/score is claimed by this check.
    r=subprocess.run([sys.executable,'-I','-B','-S','-c',REPLAY,str((stage/'source').resolve()),str(stage.resolve()),str(out.resolve())],
                     check=True,capture_output=True,text=True,stdin=subprocess.DEVNULL,
                     env={'PATH':'/usr/bin:/bin'},timeout=120)
    return json.loads(r.stdout)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='action',required=True)
    a=sub.add_parser('runtime-inventory');a.add_argument('root',type=Path);a.add_argument('inventory',type=Path)
    a=sub.add_parser('prepare');a.add_argument('stage',type=Path);a.add_argument('input',type=Path);a.add_argument('config',type=Path)
    for action in ('probe','launch','verify'):
        a=sub.add_parser(action);a.add_argument('stage',type=Path);a.add_argument('manifest_sha256');a.add_argument('out',type=Path)
        if action in ('probe','launch'):
            a.add_argument('--runtime-root',type=Path);a.add_argument('--runtime-sha256')
        if action=='launch':a.add_argument('--ack-independent-custody',action='store_true')
    a=p.parse_args()
    if a.action=='runtime-inventory':
        if a.inventory.exists():raise ValueError('runtime inventory already exists')
        info=runtime_identity(a.root);save(a.inventory,info);print(info['sha256'])
    elif a.action=='prepare':print(prepare(a.stage,a.input,a.config))
    elif a.action=='probe':
        if not probe(a.stage,a.manifest_sha256,a.out,a.runtime_root,a.runtime_sha256):raise SystemExit(2)
    elif a.action=='launch':launch(a.stage,a.manifest_sha256,a.out,a.ack_independent_custody,a.runtime_root,a.runtime_sha256)
    else:print(json.dumps(verify(a.stage,a.manifest_sha256,a.out),indent=2))
if __name__=='__main__':main()
