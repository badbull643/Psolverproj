"""Fresh B replay and frozen reference validation; no reference or audit files in workers."""
import collections,csv,hashlib,time,subprocess,os,sys
from fractions import Fraction
from run import *
from psolve import base_engine as B,base_objects as O,cross_checker as C,residual_unified as U,mission as M
def norm(v):return int(v) if type(v)is Fraction and v.denominator==1 else str(v) if type(v)is Fraction else v
def match(a,b):
    if type(b)is bool:return type(a)is bool and a==b
    if a is None or type(a)is bool:return False
    try:return Fraction(str(a))==Fraction(str(b))
    except (ValueError,TypeError,ZeroDivisionError):return a==b
def main():
    refs=load(ROOT/'references.json');hashes=load(ROOT/'input_hashes.json');cat=load(ROOT/'catalogue.json')
    old={(r['cohort'],r['id']):r for r in load(V208/'summary.json')['rows'] if r['mode']=='v208'}
    rows=[]
    for j,mode in matrix():
        co,i=j['cohort'],j['id'];key=co+'/'+i;out=ROOT/'results'/co/mode/i
        proc=load(out/'process.json');r=load(out/'answer.json') if (out/'answer.json').exists() else {}
        truth=refs[key];err=None;checked=correct=False;root=None;replay=0;blocked={};hits={}
        try:
            assert proc['exit']==0 and not proc['watchdog']
            assert proc['inventory']==inventory(mode)
            assert proc['data_files']==['acquired.json','problem.json']
            assert proc['input_sha']==hashes[key]==digest(input_path(j))
            assert proc['acquired_count']==len(cat)==25 and proc['acquired_hash']==digest(ROOT/'catalogue.json')
            assert r and r['task_digest']==M.digest(M.normalize(load(input_path(j))))
            assert sum(r['work'].values())==r['total_paid'] and 0<=r['total_paid']<=j['cap']
            assert set(r.get('learned_hits',{}))<={x['name'] for x in cat}
            hits=r.get('learned_hits',{});blocked={k.removeprefix('blocked_host:'):v for k,v in r['dispatch_stats'].items() if k.startswith('blocked_host:')}
            if mode!='v208-baseline':
                approved={'claim-obligation','freeze-obligation','semantic-root'}
                if mode=='literal-foundation':approved|={'semantic-prepare','semantic-complete'}
                assert r['host_registry_size']==len(approved) and set(r['host_registry'])==approved
                assert {k.removeprefix('host:') for k in r['dispatch_stats'] if k.startswith('host:')}<=approved
            if r.get('verified'):
                if mode=='v208-baseline':
                    m=U.Meter(j['cap'],time.monotonic()+30);a=O.Arena(m);t=B.mission_task(a,load(input_path(j)));w=a.unpack(r['certificate']);root=w.args[1].op
                    val=norm(a.value(C.Checker(a,m).check(t,w)));replay=m.paid
                else:
                    env=dict(os.environ,PYTHONPATH=str(source(mode).parent),PYTHONDONTWRITEBYTECODE='1')
                    q=subprocess.run([sys.executable,str(ROOT/'audit/replay_foundation.py'),str(input_path(j)),str(out/'answer.json'),str(j['cap'])],cwd=ROOT,env=env,capture_output=True,text=True,timeout=40)
                    assert q.returncode==0,(q.stdout,q.stderr)
                    z=json.loads(q.stdout);val=z['value'];root=z['root'];replay=z['paid']
                    if mode=='scalar-core':assert 'proof/semantic-step' not in z['proofs']
                assert val==r['answer'] and type(val)is type(r['answer'])
                checked=True;correct=match(val,truth)
                assert correct
        except Exception as ex:err=repr(ex);checked=correct=False
        row=dict(cohort=co,id=i,mode=mode,correct=correct,verified=r.get('verified',False),checked=checked,error=err,reference=truth,answer=r.get('answer'),root=root,paid=r.get('total_paid',0),replay_paid=replay,cpu=proc['cpu'],wall=proc['wall'],reason=r.get('reason'),blocked_hosts=blocked,learned_hits=hits,checker_blocks=r.get('denied_checker_ops'),baseline_archived=old[(co,i)]['correct'])
        dump(out/'replay.json',row);rows.append(row);print(co,i,mode,correct,err,flush=True)
    agg={}
    for mode in MODES:
        z=[x for x in rows if x['mode']==mode];blk=collections.Counter()
        for x in z:blk.update(x['blocked_hosts'])
        agg[mode]=dict(total=len(z),correct=sum(x['correct'] for x in z),wrong=sum(x['verified'] and not x['correct'] for x in z),errors=sum(x['error'] is not None for x in z),paid=sum(x['paid'] for x in z),replay_paid=sum(x['replay_paid'] for x in z),cpu=sum(x['cpu'] for x in z),wall=sum(x['wall'] for x in z),blocked_hosts=blk,reasons=collections.Counter(x['reason'] for x in z if not x['correct']),actual_rule_hits=sum(sum(x['learned_hits'].values()) for x in z),root_proofs=collections.Counter(x['root'] for x in z if x['correct']),archived_disagreements=[x['cohort']+'/'+x['id'] for x in z if mode=='v208-baseline' and x['correct']!=x['baseline_archived']])
    dump(ROOT/'summary.json',dict(aggregates=agg,rows=rows))
    print(json.dumps(agg,indent=2))
if __name__=='__main__':main()
