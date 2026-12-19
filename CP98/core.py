"""One bounded online policy search in the CP88 arena. No external labels."""
from collections import Counter, defaultdict, deque
from contextlib import nullcontext
from pathlib import Path
from random import Random
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
# Historical checkpoints import siblings by short names. Keep CP88's module
# resolution (notably CP86's engine and experiment) intact outside this import.
paths = sys.path[:]
try:
    from CP97 import refine
    import abstract as classes
    import probes
    import evolve
    import worlds
    import policy
    from CP94 import engine as methods
finally:
    sys.path[:] = paths

WINDOW = 8
WIDTH = 64
MODES = ('off', 'frozen', 'isolated', 'shared')


def load(a, path):
    obj = json.loads((ROOT / path).read_text())
    return obj


class Library:
    def __init__(self, a):
        self.a = a
        self.probes = classes.learned(a)
        self.key, self.priority, self.quota, _ = a.unpack(load(a, 'CP96/model.json')['state']).args
        self.rule = a.unpack(load(a, 'CP97/model.json')['state'])
        self.gate = a.unpack(load(a, 'CP97/gate.json')['state'])
        self.method = a.unpack(load(a, 'CP94/results.json')['method'])
        self.budget = a.unpack(load(a, 'CP93/expanded.json')['run']['state']).args[0]
        choices = load(a, 'CP92/results.json')['runs']
        best = max((r for r in choices if r['arm']=='discover'), key=lambda x:x['training_auc'])
        self.predictor = a.unpack(best['state']).args[0]
        self.sources = [probes.decode(k) for k in probes.used(self.predictor)]
        self.keys = {}
        self.cost = Counter()

    def assign(self, items):
        fresh = list(dict.fromkeys(x for x in items if x not in self.keys))
        if fresh:
            # Atomless structures have no atom pairs.
            leaves = [x for x in fresh if any(n.kind=='atom' for _,n in classes.sites(x))]
            for x in fresh:
                self.keys[x] = 0
            if leaves:
                cols, costs = classes.inspect(leaves, self.probes, classes.inputs_used(self.key))
                labels = classes.partition(self.key, cols, len(leaves))
                self.keys.update(zip(leaves,labels))
                self.cost['probe_units'] += sum(costs.values())
                self.cost['trees'] += len(leaves)
        return [self.keys[x] for x in items]


def credit(entries, candidate):
    # CP92 pair credit on observed positives vs observed non-winners.
    # Unknown (never tried) choices are omitted.
    points = total = 0
    for rows, hits in entries:
        values = [evolve.evaluate(candidate,x) for x in rows]
        idx = sorted(range(len(rows)),key=values.__getitem__)
        k = sum(hits)
        obj = object.__new__(worlds.Outcomes)
        obj.wins = dict(enumerate(hits))
        obj.offset = k*(k-1)
        points += obj.credit(idx,values)
        total += 2*k*(len(rows)-k)
    return points,total


class Bank:
    def __init__(self, lib):
        self.lib = lib
        self.a = a = lib.a
        self.program = a.atom('index')
        self.editor = evolve.initial(a)[1]
        self.labels = {}
        self.individual = defaultdict(Counter)
        self.stats = defaultdict(Counter)
        self.folds = defaultdict(dict)
        self.sources = defaultdict(set)
        self.origins = defaultdict(set)
        self.training_kinds = set()
        self.records = deque(maxlen=48)
        self.budget = dict(index=0,checks=0,reads=0,updates=0,last_checks=0,last_reads=0)
        self.tick = 0
        self.updates = []
        self.activity = Counter()
        self.calibrating = True
        self.solved = 0

    def start(self,horizon):
        self.calibrating = self.calibrating and policy.decide(self.lib.budget,self.budget,horizon)
        self.pending = []
        self.metrics = Counter()
        self.raw = []
        self.features = {}
        self.kinds = set()

    def capture(self, code, offset, value):
        # CP91's actual return streams for CP92, reduced after each trial.
        self.raw.append((code.co_qualname,value))

    def monitor(self):
        if self.calibrating:
            return probes.monitor({name for name,_,_ in self.lib.sources},self.capture)
        return nullcontext()

    def features_of(self, tag):
        if tag not in self.features:
            stats = self.stats[tag]
            signals = self.folds[tag]
            row = dict(group=tag,trials=stats['trials'],hits=stats['hits'],reads=stats['reads'])
            for key in self.lib.sources:
                row[probes.label(key)] = signals.get(key,0)
            row['prediction'] = evolve.evaluate(self.lib.predictor,row)
            # CP91 schema expansion on past receipts, never the current answer.
            for i in range(3):
                for op in evolve.OPS:
                    row[f'obs{i}_{op}'] = signals.get(('receipt',(i,),op),0)
            self.features[tag]=row
        return self.features[tag]

    def menu(self,items):
        """Return original indices, plus a handle to credit attempted alternatives."""
        count = len(items)
        if count<2:
            return list(range(count)), None
        items = items[:WIDTH]
        labels = [self.labels.setdefault(x,t) for x,t in zip(items,self.lib.assign(items))]
        order,_ = classes.schedule(labels,range(len(items)),self.lib.priority,self.lib.quota)
        ranks = dict(zip(order,range(len(items))))
        rows = [dict(self.features_of(tag),index=i,abstract=ranks[i])
                for i,tag in enumerate(labels)]
        plan,_ = evolve.rank(self.program,rows)
        handle = (items,labels,rows,[])
        self.pending.append(handle)
        self.metrics['menus']+=1
        self.metrics['ranked']+=len(items)
        self.metrics['rank_units']+=len(items)*(classes.size(self.program)+len(items).bit_length())
        if plan!=list(range(len(items))):
            self.metrics['changed']+=1
            self.metrics['first_changed']+=int(plan[0]!=0)
        return plan+list(range(len(items),count)),handle

    def attempt(self,handle,i,ok,cost,values=()):
        if handle is not None and i<WIDTH:
            # Native checks have already established the local outcome.
            handle[3].append((i,int(ok),int(cost),self.raw,values))
        self.raw=[]

    def fold(self,tag,key,value):
        col = self.folds[tag]
        result = evolve.OPS[key[2]](col[key],value) if key in col else value
        col[key] = max(-2**31,min(2**31-1,result))
        self.metrics['updates']+=1

    def finish(self,kind,success):
        self.tick+=1
        self.solved+=int(success)
        records=[]
        for items,labels,rows,trials in self.pending:
            if not trials:
                continue
            seen={}
            for i,hit,cost,events,values in trials:
                tag=labels[i]
                self.kinds.update(self.sources[tag])
                self.metrics['checks']+=1
                self.metrics['reads']+=cost
                seen[i]=max(seen.get(i,0),hit)
                stats=dict(trials=1,hits=hit,reads=cost)
                self.individual[items[i]].update(stats)
                self.stats[tag].update(stats)
                self.sources[tag].add(kind)
                self.origins[items[i]].add(kind)
                if self.calibrating:
                    for path,v in probes.leaves((hit,cost,len(values))):
                        for op in evolve.OPS:
                            self.fold(tag,('receipt',path,op),v)
                    for source,value in events:
                        for key in self.lib.sources:
                            if key[0]==source:
                                self.fold(tag,key,1 if key[1] is None else int(value))
            if 0<sum(seen.values())<len(seen):
                self.training_kinds.add(kind)
                self.records.append(([rows[i] for i in seen],list(seen.values())))
                self.metrics['contrasts']+=1
            records.append(self.a.call('choices',self.a.seq(*items),self.a.datum(labels),
                self.a.datum([(i,hit,cost) for i,hit,cost,_,_ in trials])))
        if self.calibrating and self.metrics['checks']:
            b=self.budget
            b['index']+=1
            for k in ('checks','reads','updates'):
                b[k]+=self.metrics[k]
            b.update(last_checks=self.metrics['checks'],last_reads=self.metrics['reads'])
        self.metrics['other_kinds']=len(self.kinds-{kind})
        self.metrics['collecting']=int(self.calibrating)
        self.activity.update(self.metrics)
        self.pending.clear()
        self.raw=[]
        return self.a.seq(*records)

    def improve(self):
        # Every challenger is a bounded B program. The native engine retains
        # its own caps, evidence checks, and final authority over answers.
        a=self.a
        proposals={}
        current=self.program
        editor=self.editor
        attempts=edits=0
        if self.records:
            rng=Random(98000+self.tick)
            fields=tuple(self.records[-1][0][0])
            leaves=[a.atom(t) for t in (*fields,-1,0,1,2)]
            def draws():
                return tuple(rng.getrandbits(24) for _ in range(4))
            def score(p):
                if p not in proposals:
                    points,total=credit(self.records,p)
                    proposals[p]=(points,-classes.size(p))
                return proposals[p]
            # CP94's saved editor and CP90's self-edited versions compete
            # on the same recorded choices. Also allow any single feature.
            for t in fields:
                if score(a.atom(t))>score(current):
                    current=a.atom(t)
            for step in range(2):
                alternatives=[editor]+[evolve.edit(a,editor,editor,draws()) for _ in range(2)]
                candidates=[]
                for e in dict.fromkeys(alternatives):
                    children=[evolve.edit(a,e,current,draws(),fields) for _ in range(6)]
                    candidates.extend((x,e) for x in children)
                env=dict(price=-score(current)[0],size=classes.size(current),round=step,
                         birth=self.tick,parent=-score(self.program)[0],attempts=attempts,
                         last=-score(current)[0],total=-sum(s[0] for s in proposals.values()),
                         repeats=attempts-edits)
                for _ in range(8):
                    p=methods.graft(a,self.lib.method.args[1:],current,env,draws(),leaves)
                    attempts+=1
                    edits+=int(p not in proposals)
                    candidates.append((p,editor))
                for p,e in candidates:
                    if score(p)>score(current):
                        current,editor=p,e
        before=self.program
        self.editor,self.program=editor,current
        changed=0
        checks=sum(s['trials'] for s in self.individual.values())
        reads=sum(s['reads'] for s in self.individual.values())
        if checks and evolve.evaluate(self.lib.gate,dict(checks=checks,reads=reads,solved=self.solved))>0:
            items=list(self.labels)
            old=tuple(self.labels.values())
            hist={k:refine.np.array([self.individual[x][k] for x in items],dtype=refine.np.int64)
                  for k in refine.SIGNALS}
            new=refine.execute(old,hist,self.lib.rule)
            changed=sum(x!=y for x,y in zip(old,new))
            if changed:
                self.labels=dict(zip(items,new))
                self.stats.clear()
                self.sources.clear()
                self.folds.clear()
                for x,y in self.labels.items():
                    self.stats[y].update(self.individual[x])
                    self.sources[y].update(self.origins[x])
        record=dict(tick=self.tick,proposals=len(proposals),grafts=attempts,
                    changed=before is not current,reassigned=changed,
                    program=classes.raw(current),editor=classes.raw(editor),
                    kinds=sorted(self.training_kinds))
        self.updates.append(record)
        self.activity['revisions']+=int(changed>0)
        self.activity['policy_changes']+=int(before is not current)
        self.activity['proposals']+=len(proposals)
        self.activity['grafts']+=attempts

    def snapshot(self):
        a=self.a
        members=a.seq(*(a.call('member',x,a.atom(k),a.datum(dict(self.individual[x])))
                        for x,k in self.labels.items()))
        return a.call('policy',self.program,self.editor,members,a.datum(self.updates),
                      a.datum(self.budget),a.datum(dict(self.activity)))


class Learner:
    def __init__(self,a,mode,horizon):
        self.lib=Library(a)
        self.a=a
        self.mode=mode
        self.horizon=horizon
        self.banks={}
        self.log=[]

    def begin(self,kind):
        key=kind if self.mode=='isolated' else '*'
        if key not in self.banks:
            b=self.banks[key]=Bank(self.lib)
            if self.mode=='frozen':
                b.program=self.a.atom('abstract')
        self.active=self.banks[key]
        self.active.start(self.horizon)
        return self.active

    def finish(self,job,kind,status):
        b=self.active
        prior=b.program
        trace=b.finish(kind,status in ('verified','proved','conjecture'))
        if self.mode!='frozen' and b.tick%WINDOW==0:
            b.improve()
        self.log.append(self.a.call('experience',job,prior,trace,b.program,b.editor))
        return dict(b.metrics)

    def snapshot(self):
        a=self.a
        return a.call('cp98',a.atom(self.mode),a.atom(self.horizon),a.seq(*self.log),
                      a.seq(*(a.call('bank',a.atom(k),b.snapshot()) for k,b in self.banks.items())),
                      a.datum(dict(self.lib.cost)))

    def report(self):
        return {k:dict(ticks=b.tick,activity=dict(b.activity),updates=b.updates,
                       classes=len(set(b.labels.values()))) for k,b in self.banks.items()}
