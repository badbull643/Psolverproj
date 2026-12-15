"""V157 opt-in proof-first admission over the existing task population.

The host enumerates a bounded grammar of integer parameter variants and
reads existing context/domain preconditions. Ordinary T tasks select among
those facts and emit existing transport descriptors. The original exact
certificate checker alone establishes equivalence on the target. No
literal sampling or new mathematical opcode, agenda rule, or proof rule.
"""
from dataclasses import dataclass
from copy import deepcopy
from functools import partial
import time
from . import (terms as T, reasoning as R, task_population as Q,
               compose_agenda as A, budget_naming as B, projection as P,
               lane_tasks as L, factor_population as FP,
               symbolic_control as M)

# The frozen Agenda constructor hard-codes this cap. Keep it unchanged
# for historical replay; regression tests exercise agreement with Agenda.
LITERAL_TRAINING_CAP=4096

@dataclass(frozen=True)
class Admission:
    env:tuple
    state:str
    table_rows:int
    ground:int
    assignments:int
    reason:str

def probe(source,env,assignment_cap):
    """Existing context admission and exact subset-domain size, no iteration."""
    env=tuple(sorted(dict(env).items()))
    try:
        c=A.context(source,dict(env),assignment_cap)
        domain=T.fast(source.args[1])(dict(env))
        n=domain.size()
        if type(n) is not int or n<0:raise A.Unsupported('unknown literal domain size')
        ground=P.ground_size(c.ground,dict(env))
        assignments=c.shape.assignments if c.mode=='universal' else ground*P.ground_size(c.outer,dict(env))
        state='trainable' if n<=LITERAL_TRAINING_CAP else 'proof_only'
        return Admission(env,state,n,ground,assignments,'' if state=='trainable' else 'literal training cap'),c
    except (A.Unsupported,ValueError,TypeError,KeyError,IndexError,ArithmeticError) as e:
        return Admission(env,'unsupported',-1,-1,-1,str(e)),None

def variants(source,env,radius=16,cap=32):
    """Target plus bounded one-coordinate integer moves toward zero.

    No parameter is identified as 'size'; no semantic assertion is made
    about a variant. The context/size checks and target proof are separate.
    """
    if type(radius) is not int or not 1<=radius<=128 or type(cap) is not int or not 1<=cap<=128:
        raise ValueError('invalid variant budget')
    p=dict(env)
    if any(type(k) is not str or type(v) is not int for k,v in p.items()):raise ValueError('integer parameter environment required')
    used={n.args[0] for n in T.walk(source) if n.op=='param'}
    keys=tuple(k for k in sorted(p) if k in used)
    out=[tuple(sorted(p.items()))]
    for step in range(1,radius+1):
        for k in keys:
            if step>abs(p[k]):continue
            q=dict(p);q[k]-=step if p[k]>0 else -step
            if len(out)>=cap:return tuple(out)
            out.append(tuple(sorted(q.items())))
    return tuple(out)

def training_query():
    # Row: (index, state, literal rows, distance, available, spent).
    x=T.var('_admission');rows=T.param('_admissions')
    return T.minimum(x,rows,T.wrap((-x[2],x[3],x[0])),(x[1]=='trainable')&x[4])

def transport_query():
    # Row: (rank, program name, valid existing transport descriptor).
    r,s=map(T.var,('_candidate','_selected'));rows=T.param('_programs')
    best=T.minimum(r,rows,r[0])
    return T.image(s,T.setof(r,rows,r[0]==best),s[2])

def transport_optimize(original,d,ins,continuation,spent):
    """Adapt existing optimizer input shape for a singleton transport.
    No optimization or proof behavior is changed.
    """
    if len(ins)==1 and isinstance(ins[0].result,dict) and 'checks' in ins[0].result:
        r=ins[0].result;p=ins[0].public
        checks=r['checks']
        cert=checks[0].get('certificate') if len(checks)==1 else None
        if (cert is None or p!=('transport',True,Q.result_digest(r)) or
            not R.same(R.decode(cert['source']),Q.decode_goal(d)) or cert['parameters']!=dict(d[Q.ENV]) or
            cert['program']!=r['program']):
            return Q.Step('failed',0,result={'error':'positive target-bound singleton transport required'},public=('unsupported',))
        ins=(Q.Input({'certificate':cert},p),)
    return original(d,ins,continuation,spent)

class Scope(FP.Population):
    """Attach a V155 lane controller to an already initialized population.

    All evaluator, capabilities, evidence, admission and task identities
    are shared. Only the per-cohort control bookkeeping is new.
    """
    def __init__(self,root,ctx,arms):
        L.LanePopulation.__init__(self,[ctx],arms,root.limits,root.cap.library,root.mode,shared=(root.cap,root.pop))
        self.policy=root.policy;self.name=root.name;self.query=root.query;self.active=root.active
        self.window=root.window;self.fusions=[];self.calls=[];self.gates=[]
        self.use_templates=root.use_templates;self._templates={}

class Runtime:
    """One actual V155 population for all targets, scopes and meta tasks."""
    def __init__(self,limits,library,policy,fallback_name,arms=('primitive','intermediate','hierarchical'),
                 radius=16,variant_cap=32,stage_trials=1536,context_trials=3072):
        if type(stage_trials) is not int or type(context_trials) is not int or not 1<=stage_trials<=context_trials<=100000:
            raise ValueError('invalid construction staging')
        if type(radius) is not int or not 1<=radius<=128 or type(variant_cap) is not int or not 1<=variant_cap<=128:
            raise ValueError('invalid variant budget')
        self.limits=limits;self.library=library;self.policy=policy;self.fallback_name=fallback_name;self.arms=tuple(arms)
        if not self.arms or len(set(self.arms))!=len(self.arms):raise ValueError('invalid lane arms')
        self.radius=radius;self.variant_cap=variant_cap;self.stage_trials=stage_trials;self.context_trials=context_trials
        self.root=FP.Population([],(),limits,library,'round_robin',policy,fallback_name)
        self.pop=self.root.pop;self.cap=self.root.cap
        self.pop.handlers['optimize']=partial(transport_optimize,self.pop.handlers['optimize'])
        self.probes={};self.scopes={};self.exhausted=set();self.catalog={};self.requests=[]
    def key(self,source,env):
        return Q.digest((Q.term_data(source),tuple(sorted(dict(env).items()))))
    def inspect(self,source,env):
        k=self.key(source,env)
        if k not in self.probes:self.probes[k]=probe(source,env,self.limits['assignment_cap'])
        return self.probes[k]
    def scope(self,source,admission,ctx):
        k=self.key(source,admission.env)
        if admission.state!='trainable' or ctx is None:raise ValueError('literal admission required')
        if k not in self.scopes:
            self.scopes[k]=Scope(self.root,ctx,self.arms)
        return self.scopes[k]
    def term(self,query,env,emit=False):
        d=Q.descriptor('term',query,env=env,options={'emit':True} if emit else {})
        i=self.pop.submit(d)
        if self.pop.records[i].status=='pending':self.pop.step(i)
        r=self.pop.records[i]
        if r.status!='done':raise ValueError('meta query failed')
        return i,r.public
    def checked(self,i):
        """Rebind actual immutable successful singleton proof to its request.
        The existing transport capability generated and replayed its certificate.
        """
        r=self.pop.records[i]
        if r.spec[Q.KIND]!='transport' or r.status!='done' or not isinstance(r.result,dict):
            raise ValueError('completed transport task required')
        z=r.result
        if r.public!=('transport',True,Q.result_digest(z)) or len(z['checks'])!=1 or 'certificate' not in z['checks'][0]:
            raise ValueError('positive singleton proof required')
        c=z['checks'][0]['certificate'];p=z['program']
        if (c['program']!=p or not R.same(R.decode(c['source']),Q.decode_goal(r.spec)) or
                c['parameters']!=dict(r.spec[Q.ENV])):
            raise ValueError('foreign certificate')
        co=dict(r.spec[Q.OPTIONS])['cohort']
        if co!=((r.spec[Q.GOAL],r.spec[Q.ENV]),):raise ValueError('foreign cohort')
        return r,c,p,R.decode(dict(r.spec[Q.OPTIONS])['expanded'])
    def adopt(self,i,preferred=False):
        """Acquire a name only from an actual positive completed proof.
        Explicit adoption also supports an externally chosen program tested
        as an ordinary transport task in this very population.
        """
        r,c,p,e=self.checked(i)
        k=(p['name'],i);old=self.catalog.get(k)
        self.catalog[k]=dict(name=p['name'],proof=i,source=r.spec[Q.GOAL],env=r.spec[Q.ENV],
                            program=deepcopy(p),expanded=e,cost=len(A.op_cost(e)),
                            preferred=bool(preferred or (old and old['preferred'])))
        return p['name']
    def harvest(self,scope):
        best=A.distill(L.contexts(scope.co,self.limits)[0],R.decode(scope.best['expanded']))['name'] if scope.best else None
        selected=None
        for req in scope.proof_requests:
            i=req['task'];rec=self.pop.records[i]
            if rec.status=='done' and rec.public[1] is True:
                # Existing successful result is already sealed by its public digest.
                if (req['program'],i) not in self.catalog or req['program']==best and not self.catalog[(req['program'],i)]['preferred']:
                    self.adopt(i,req['program']==best)
                if req['program']==best:selected=i
        return selected
    def request(self,source,parameters):
        s=Session(self,source,parameters);self.requests.append(s);return s
    def optimization_task(self,session,limit,quantum):
        if session.runtime is not self or session.status!='represented' or session.proof is None:
            raise ValueError('checked session required')
        if type(limit) is not int or not 1<=limit<=P.MAX_NODES or type(quantum) is not int or not 1<=quantum<=limit:
            raise ValueError('invalid optimizer limits')
        _,cert,_,_=self.checked(session.proof)
        if not R.same(R.decode(cert['source']),session.source) or cert['parameters']!=dict(session.env):
            raise ValueError('foreign session certificate')
        d=Q.descriptor('optimize',session.source,dict(session.env),options={'limit':limit,'quantum':quantum},deps=(session.proof,))
        return self.pop.submit(d)

class Session:
    def __init__(self,runtime,source,parameters):
        self.runtime=runtime;self.source=source;self.env=tuple(sorted(dict(parameters).items()))
        self.admission,self.ctx=runtime.inspect(source,self.env)
        if self.admission.state=='unsupported':
            self.candidates=[(self.admission,self.ctx)]
        elif self.admission.state=='trainable':
            self.candidates=[(self.admission,self.ctx)]
        else:
            self.candidates=[runtime.inspect(source,p) for p in variants(source,self.env,runtime.radius,runtime.variant_cap)]
        self.spent=0;self.attempts=[];self.incompatible={};self.tried=set();self.trace=[];self.proof=None;self.status='pending'
        self.scope_keys=[];self.last_stop=None
    def choose_training(self):
        rows=[];rt=self.runtime
        for i,(a,c) in enumerate(self.candidates):
            k=rt.key(self.source,a.env);scope=rt.scopes.get(k);spent=0 if scope is None else scope.spent
            distance=sum(abs(v-dict(self.env)[p]) for p,v in a.env)
            rows.append((i,a.state,a.table_rows,distance,k not in rt.exhausted and spent<rt.context_trials,spent))
        eligible=[(-v[2],v[3],v[0]) for v in rows if v[1]=='trainable' and v[4]]
        task,v=rt.term(training_query(),{'_admissions':tuple(rows)})
        if v!=(min(eligible) if eligible else None):raise ValueError('admission choice mismatch')
        self.trace.append(dict(kind='choose_training',task=task,rows=R.encode(tuple(rows)),choice=R.encode(v)))
        return None if v is None else v[-1]
    def programs(self):
        rt=self.runtime;by_name={};sourcewire=Q.term_data(self.source)
        for entry in rt.catalog.values():
            name=entry['name']
            if name in self.tried or name in self.incompatible:continue
            try:
                e,_=A.execute(self.ctx,entry['program'])
                if e!=entry['expanded']:raise ValueError('program expansion changed')
            except (A.Unsupported,ValueError,TypeError,KeyError) as exc:
                self.incompatible[name]=str(exc);continue
            rank=(int(entry['source']!=sourcewire),int(not entry['preferred']),entry['cost'],name,entry['proof'])
            d=L.proof_descriptor(L.sources([self.ctx]),e)
            row=(rank,name,d)
            if name not in by_name or rank<by_name[name][0]:by_name[name]=row
        return tuple(sorted(by_name.values(),key=lambda r:r[0]))
    def try_program(self,rows):
        rt=self.runtime
        task,value=rt.term(transport_query(),{'_programs':rows},emit=True)
        expected=frozenset((min(rows,key=lambda r:r[0])[2],))
        if value!=expected:raise ValueError('transport selection mismatch')
        rank,name,d=min(rows,key=lambda r:r[0]);i=rt.pop.identity(d)
        if i not in rt.pop.records or rt.pop.records[i].spec!=d:raise ValueError('transport emission failed')
        rec=rt.pop.records[i];new=rec.status=='pending'
        if new:rt.pop.step(i)
        if rec.status!='done' or rec.result['program']['name']!=name:raise ValueError('unmatched target proof')
        self.tried.add(name)
        self.attempts.append(dict(name=name,origin=rank[-1],selector=task,proof=i,paid=new,accepted=rec.public[1],
                                  rejection=rec.result['checks'][0].get('rejection')))
        if rec.public[1] is True:
            rt.checked(i);rt.adopt(i,True);self.proof=i;self.status='represented'
        return self.status
    def train(self,index,ceiling,deadline):
        rt=self.runtime;a,c=self.candidates[index];k=rt.key(self.source,a.env);scope=rt.scope(self.source,a,c)
        if k not in self.scope_keys:self.scope_keys.append(k)
        start=scope.spent
        limit=min(rt.context_trials,scope.spent+rt.stage_trials,scope.spent+ceiling-self.spent)
        stop='trial_cutoff'
        while scope.spent<limit:
            if deadline is not None and time.monotonic_ns()>=deadline:stop='wall_cutoff';break
            before=scope.spent
            stop=scope.advance(min(limit,scope.spent+rt.limits['quantum']),force=True)
            if stop!='trial_cutoff':
                rt.exhausted.add(k);break
            if scope.spent<=before:raise ValueError('nonprogressing construction')
        self.spent+=scope.spent-start
        selected=rt.harvest(scope)
        self.trace.append(dict(kind='train',context=R.encode(a.env),start=start,spent=scope.spent,charged=scope.spent-start,stop=stop,
                               best=M.score(scope.best),proof=selected))
        return selected,stop
    def advance(self,trial_ceiling,transfer_ceiling=8,deadline_ns=None):
        """Cumulative per-request allowances; whole scope slices are retained.
        A bounded transfer attempt is charged even if its exact task was cached.
        No promise of checkpoint serialization or hard wall interruption.
        """
        if type(trial_ceiling) is not int or not self.spent<=trial_ceiling<=100000 or type(transfer_ceiling) is not int or not len(self.attempts)<=transfer_ceiling<=128:
            raise ValueError('invalid cumulative request allowance')
        if self.status!='pending':return self.status
        if self.admission.state=='unsupported':self.status='unsupported';return self.status
        rt=self.runtime
        while True:
            if deadline_ns is not None and time.monotonic_ns()>=deadline_ns:self.last_stop='wall_cutoff';return self.last_stop
            if self.admission.state=='proof_only':
                rows=self.programs()
                if rows:
                    if len(self.attempts)>=transfer_ceiling:self.last_stop='transfer_cutoff';return self.last_stop
                    if self.try_program(rows)=='represented':return self.status
                    continue
            elif self.admission.state=='trainable':
                # Direct legacy route. A previously completed scope can be reused.
                k=rt.key(self.source,self.env);scope=rt.scopes.get(k)
                if scope is not None and scope.best is not None and (self.spent==0 or self.spent>=trial_ceiling or k in rt.exhausted or scope.spent>=rt.context_trials):
                    self.proof=rt.harvest(scope);rt.checked(self.proof);self.status='represented';return self.status
            idx=self.choose_training()
            if idx is None:self.status='bounded_unrepresented';self.last_stop='training_contexts_exhausted';return self.status
            if self.spent>=trial_ceiling:self.last_stop='trial_cutoff';return self.last_stop
            selected,stop=self.train(idx,trial_ceiling,deadline_ns)
            if self.admission.state=='trainable' and selected is not None:
                self.proof=selected;rt.checked(selected);self.status='represented';return self.status
            if stop=='wall_cutoff':self.last_stop=stop;return stop
    def report(self):
        return dict(parameters=dict(self.env),admission=self.admission.__dict__,candidates=[a.__dict__ for a,_ in self.candidates],
                    spent=self.spent,attempts=self.attempts,incompatible=self.incompatible,trace=self.trace,proof=self.proof,status=self.status,last_stop=self.last_stop)
