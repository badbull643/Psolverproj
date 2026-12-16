"""Recover concrete boundaries of actual archived V191 proof programs.
Runs solely in parent archive environment (NOT an inference worker). Original
root verifier first; then original replay checker with observational wrappers.
No new proofs invented. Unknown runtime objects are explicitly opaque.
"""
import collections, dataclasses, hashlib, json, time
from pathlib import Path
from fractions import Fraction
from psolve import base_objects as O, base_engine as B, recursive_engine as Z
from psolve import mission as M, mission_engine as E, reasoning as R, terms as T
from psolve import discovery_rules as D, inference_vm as F, denotation as N, residual_unified as U
from archive_inventory import ROOT, PRE, read, sha
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def stamp(x):return hashlib.sha256(canon(x).encode()).hexdigest()
class SnapshotError(Exception):pass
def portable(x):
    if isinstance(x,N.Goal):
        return ['goal',{'kind':x.kind,'live':list(x.live),'guard':x.c,'score':x.s,'weights':list(x.weights),
            'nodes':portable(x.e.nodes),'deps':[sorted(q) for q in x.e.deps],
            'carriers':[portable(q) for q in x.e.slots]}]
    if type(x) is range:return ['range',x.start,x.stop,x.step]
    if isinstance(x,T.Node):return ['term',R.encode(x)]
    if type(x) in (bool,int,str,type(None),Fraction):return R.encode(x)
    if type(x) in (list,tuple):return [type(x).__name__,[portable(q) for q in x]]
    if type(x) in (set,frozenset):return [type(x).__name__,sorted([portable(q) for q in x],key=canon)]
    if isinstance(x,dict):return ['dict',sorted([[portable(k),portable(v)] for k,v in x.items()],key=canon)]
    raise SnapshotError(type(x).__name__)
class Capture:
    def __init__(self):
        self.states={};self.events=[];self.stack=[];self.opaque=collections.Counter()
    def state(self,x):
        try:d=portable(x)
        except SnapshotError as e:self.opaque[str(e)]+=1;return {'opaque_type':str(e)}
        k=stamp(d);self.states[k]=d;return {'sha256':k}
    def start(self,kind,op,x,argument,paid):
        i=len(self.events);p=self.stack[-1] if self.stack else None
        self.events.append(dict(id=i,parent=p,kind=kind,op=op,source=self.state(x),argument=argument,paid_start=paid))
        self.stack.append(i);return i
    def end(self,i,value,paid):
        if self.stack.pop()!=i:raise AssertionError('trace stack')
        self.events[i].update(target=self.state(value),paid_end=paid)
    def wrap(self,rule):
        def call(x,arg,m):
            i=self.start('typed-instruction',rule.name,x,arg,m.paid)
            self.events[i].update(source_sort=rule.source,target_sort=rule.target)
            y=rule.apply(x,arg,m)
            self.end(i,y,m.paid);return y
        return dataclasses.replace(rule,apply=call)
class Checker(D.Checker):
    def __init__(self,m,c):super().__init__(m);self.capture=c
    def closed(self,t,p,program=None):
        i=self.capture.start('closed',program['op'],(t,p),program,self.m.paid)
        v,q=super().closed(t,p,program)
        self.capture.end(i,v,self.m.paid);return v,q
    def finite(self,g,program=None):
        i=self.capture.start('finite',program['op'],g,program,self.m.paid)
        v,q=super().finite(g,program)
        self.capture.end(i,v,self.m.paid);return v,q
def main():
    rawdir=ROOT/'diagnostics'/'recovered';rawdir.mkdir(exist_ok=True)
    inventory=read(ROOT/'diagnostics'/'archive_inventory.json')
    curriculum=set("""regression_exposed/C2 regression_exposed/D1 regression_exposed/D3 regression_fresh/C1 regression_fresh/D4 new_evaluate/06 fresh_transfer/05 v188_representation/06 v197_fresh/09 regression_exposed/N5 regression_fresh/N3 regression_exposed/N6 v187_symbolic/02 v187_symbolic/03 v187_symbolic/05 v188_representation/05 regression_fresh/A2 v189_composition/08""".split())
    sources=[x for x in inventory['rows'] if x.get('historical',{}).get('embedded_kind')=='v191_discovery' and x['cohort']+'/'+x['id'] in curriculum]
    assert len(sources)==len(curriculum)
    rows=[]
    for r in sources:
        co,k=r['cohort'],r['id'];inp=PRE/'cases'/co/(k+'.json');p=PRE/'results_v205'/co/'v204'/k/'answer.json'
        d=M.normalize(read(inp));old=read(p);h=r['historical'];row=dict(origin=co+'/'+k,input_sha256=sha(inp),archive_answer_sha256=sha(p))
        orig=F.BY.copy()
        try:
            v,paid=Z.verify(d,old['certificate'],2_000_000,time.monotonic()+40)
            if E.norm(v)!=old['answer']:raise AssertionError('historical root replay mismatch')
            a=O.Arena(U.Meter(1_000_000,time.monotonic()+10));w=a.unpack(old['certificate']);t,b=w.args
            if t is not B.mission_task(a,d) or b.op!='proof/inherited':raise AssertionError('root binding')
            cert=a.value(b.args[1])
            if cert['task_digest']!=M.digest(d):raise AssertionError('embedded binding')
            m=U.Meter(2_000_000,time.monotonic()+40);c=Capture();F.BY.update({k:c.wrap(q) for k,q in orig.items()})
            v2,_=Checker(m,c).closed(R.decode(d['term']),d['parameters'],cert['program'])
            if R.encode(v2)!=cert['value'] or E.norm(v2)!=old['answer']:raise AssertionError('instrumented replay mismatch')
            if c.stack:raise AssertionError('unclosed stack')
            row.update(accepted=True,answer=old['answer'],old_replay_paid=paid,trace_replay_paid=m.paid,events=len(c.events),portable_states=len(c.states),opaque=dict(c.opaque))
            result={'schema':'v208-offline-boundary-trace-1','provenance':row,'source_task':d,'original_program':cert['program'],'states':c.states,'events':c.events,'answer':cert['value']}
            f=rawdir/(co+'_'+k+'.json');f.write_text(json.dumps(result,sort_keys=True,indent=1)+'\n')
            row['trace_sha256']=sha(f)
        except Exception as e:row.update(accepted=False,error=type(e).__name__+': '+str(e))
        finally:F.BY.update(orig)
        rows.append(row);print(row,flush=True)
    (ROOT/'diagnostics'/'replay_summary.json').write_text(json.dumps(rows,indent=2,sort_keys=True)+'\n')
    if not all(x['accepted'] for x in rows):raise SystemExit('some source replays failed; preserve failures')
if __name__=='__main__':main()
