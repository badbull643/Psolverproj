"""Persistent finite B workspace. Only committed events are visible to retrieval."""
from collections import Counter,deque
from itertools import product
import json
from pathlib import Path
from reuse_lab import (Arena,load_c1,start,laws,expand,primitives,compose_editor,
                       execute,depth,truth,interpret,sites,raw,insist,make)

ARMS=('reset','answers','parts','shared','isolated')
LIMIT=96

def fit_value(t,table,args,m):
    if t.kind=='atom':
        return args[int(t.atom[1:])]
    insist(t.op=='F')
    x,y=[fit_value(s,table,args,m) for s in t.args]
    m['cells']+=1
    return table[x][y]

def check(a,task,t,m):
    f,data=map(a.value,task.args)
    if task.op=='separate':
        vals=truth(t,f,m),truth(t,data,m)
        return vals[0]!=vals[1],vals
    for i,xs in enumerate(product(range(len(f)),repeat=3)):
        got=fit_value(t,f,xs,m)
        if got!=data[i]:
            return False,(i,got)
    return True,(len(data),)

def audit(a,task,t):
    f,v=map(a.value,task.args)
    if task.op=='separate':
        return interpret(t,f)!=interpret(t,v)
    assert task.op=='fit'
    def run(tree,xs):
        if type(tree)==str:return xs[('p0','p1','p2').index(tree)]
        return f[run(tree[1],xs)][run(tree[2],xs)]
    form=raw(t)
    return tuple(run(form,x) for x in product(range(len(f)),repeat=3))==v

def kind(t):
    if t.op=='A':return 'separate'
    if t.op=='F' and all(v.op=='F' or v.atom in ('p0','p1','p2') for _,v in sites(t)):
        return 'fit'
    return None

def draw(a,g,contract):
    if contract=='separate':return laws(a,g)
    names=[x.atom for x in g.args[0].args[1:]]
    def convert(t):
        return a.atom('p'+str(names.index(t.atom))) if not t.args else a.call(t.op,*map(convert,t.args))
    result=[]
    for tree in expand(a,g,2):
        item=convert(tree)
        if all(t.args or t.atom in ('p0','p1','p2') for _,t in sites(item)):
            result.append(item)
    return result

class Session:
    def __init__(self,a,arm,tasks,*,bare=False):
        insist(arm in ARMS)
        self.a=a
        self.arm=arm
        self.c1=a.call("F",a.atom("x"),a.atom("y")) if bare else load_c1(a)
        self.seed=start(a,self.c1)
        self.todo=deque(tasks)
        self.events=[]
        self.index={}
        self.compiled={} # deterministic host memoization shared in every arm
    def remember(self,event):
        a=self.a
        self.events.append(event)
        if self.arm=='reset':return
        task,traces,edits,answer,summary=event.args
        src=len(self.events)-1
        def add(tag,t,role):
            key=(tag,task.op if self.arm=='isolated' else '*')
            bank=self.index.setdefault(key,{})
            bank.pop(t,None)
            bank[t]=(src,role)
        if self.arm!='answers':
            for trace in traces.args:
                t=trace.args[0]
                if t is answer:continue
                add(task.op,t,'tested')
                for path,u in sites(t):
                    if path and kind(u)=='fit':add('fit',u,'component')
            if answer.kind!='atom' or answer.atom is not None:
                for path,u in sites(answer):
                    if path and kind(u)=='fit':add('fit',u,'component')
        if answer is not a.atom(None):
            add(task.op,answer,'answer')
        if self.arm in ('shared','isolated'):
            for edit in edits.args:
                program,grammar,won=edit.args
                if won.atom:add('program',program,'procedure')
    def retrieve(self,tag,origin):
        key=tag,origin if self.arm=='isolated' else '*'
        bank=self.index.get(key,{})
        for t in reversed(bank):yield t,bank[t]
    def step(self,resume=False,allowance=LIMIT,*,history=None,learner=None):
        task=self.todo[0]
        a=self.a
        null=a.atom(None)
        m=Counter()
        logs=[]
        editlog=[]
        checked=set()
        insist(0<allowance<=LIMIT)
        if resume:
            for previous in (self.events if history is None else history):
                m['receipts_scanned']+=1
                if previous.args[0] is task:
                    insist(previous.args[3] is null)
                    checked.update(x.args[0] for x in previous.args[1].args)
            insist(checked)
            m['previous_tests']=len(checked)
        offset=len(checked)
        end=offset+allowance
        answer=null
        def attempt(t,via,src=-1,handle=None,position=None):
            nonlocal answer
            if t in checked:return False
            checked.add(t)
            if learner is not None:
                prior=m['cell_reads']+m['cells']
            ok,detail=check(a,task,t,m)
            if learner is not None:
                learner.attempt(handle,position,ok,1+m['cell_reads']+m['cells']-prior,detail)
            m['tests']+=1
            if src>=0 and via!='procedure':m['retrieved']+=1
            logs.append(a.call('trial',t,a.atom(ok),a.datum(detail),a.atom(src),a.atom(via)))
            if ok:
                insist(audit(a,task,t))
                answer=t
                m['solved']=1
                m['via_'+via]=1
                if src>=0 and task.op!=self.events[src].args[0].op:m['cross']=1
            return ok
        def ranked(stream):
            if learner is None:
                for t,source in stream:
                    yield t,source,None,None
                return
            from itertools import islice
            pending=iter((t,info) for t,info in stream if t not in checked)
            while block:=list(islice(pending,64)):
                order,handle=learner.menu([t for t,_ in block])
                for i in order:
                    yield *block[i],handle,i
        for t,(src,role),handle,i in ranked(self.retrieve(task.op,task.op)):
            if attempt(t,role,src,handle,i) or len(checked)>=min(end,offset+24):break
        if answer is null:
            prim=primitives(a,self.seed)
            queue=deque([(null,-1)]+[(p,-1) for p in prim])
            prior=list(self.retrieve('program',task.op))[:4]
            queue.extendleft((p,s) for p,(s,_) in reversed(prior))
            seen=set()
            expanded=set()
            while queue and len(checked)<end and len(seen)<12:
                prog,old=queue.popleft()
                try:g=self.seed if prog is null else execute(a,prog,self.seed,m)
                except ValueError:
                    m['invalid']+=1
                    continue
                if g not in seen:
                    seen.add(g)
                    m['grammars']+=1
                    key=g,task.op
                    if key not in self.compiled:self.compiled[key]=draw(a,g,task.op)
                    for t,_,handle,i in ranked((t,None) for t in self.compiled[key]):
                        m['candidate_visits']+=1
                        if attempt(t,'procedure' if old>=0 else 'generated',old,handle,i) or len(checked)==end:break
                    if prog is not null:editlog.append(a.call('edit',prog,g,a.atom(answer is not null)))
                    if answer is not null:break
                if old<0 and prog is not null and g not in expanded and depth(prog)<3:
                    expanded.add(g)
                    for outer in prim:
                        queue.append((compose_editor(a,outer,prog),-1))
                        m['grafts']+=1
        event=a.call('event',task,a.seq(*logs),a.seq(*editlog),answer,a.datum(dict(m)))
        self.todo.popleft()
        self.remember(event)
        return event
    def save(self):
        a=self.a
        return a.pack(a.call('continuous/v1',a.atom(self.arm),self.c1,self.seed,
                             a.seq(*self.todo),a.seq(*self.events)))
    @classmethod
    def restore(cls,d):
        a=Arena()
        node=a.unpack(d)
        insist(node.op=='continuous/v1')
        arm,c1,g,tasks,history=node.args
        s=cls(a,arm.atom,tasks.args,bare=c1 is a.call("F",a.atom("x"),a.atom("y")))
        insist(s.c1 is c1 and s.seed is g)
        for event in history.args:
            task,logs,edits,ans,m=event.args
            insist(ans is a.atom(None) or audit(a,task,ans))
            s.remember(event)
        return s
