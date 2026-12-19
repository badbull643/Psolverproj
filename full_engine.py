"""PSolver integrated entry point. Submit jobs in batches, learn between batches."""
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path
import argparse
import hashlib
import json
from tempfile import NamedTemporaryFile

from psolver import Workspace, lab
from CP99.router import score
from CP101.branches import Meter, opposite, clone, delta
from CP101.discover import predict
from CP101.run import check_inputs
from CP102.intervene import GROUPS, groups, transplant
from CP102.diagnose import contrast

ROOT = Path(__file__).resolve().parent
FORMAT = 'psolver/full-v1'
ALL_STATE = sum(GROUPS.values(),())


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


class Receipt:
    """Only native outcomes and work are exposed to the deployment gate."""
    def __init__(self):
        self.jobs = {}
        self.work = Counter()
        self.steps = 0

    def add(self,event):
        self.steps += 1
        k,s = event['kind'],event['status']
        solved,work = score(s,event['metrics'])
        self.work[k] += work
        if event['parent'] is None and s not in ('continue','waiting'):
            self.jobs[event['id']] = (k,'ok' if solved or s=='compared' else 'miss')

    def summary(self):
        grades = defaultdict(list)
        for i in sorted(self.jobs):
            k,s = self.jobs[i]
            grades[k].append(s)
        return dict(grades=dict(grades),work=dict(self.work),panel=0)


def replay(w,rows):
    meter = Meter(w)
    initial = meter.read()
    result = Receipt()
    for row in rows:
        meter.enqueue(row)
    while meter.queue:
        result.add(meter.step())
    return result,delta(initial,meter.read())


def improvement(before,after):
    """Require preservation of each internal success. Work compared within kinds."""
    if before['grades'].keys()!=after['grades'].keys():
        raise ValueError('different problems')
    gained = 0
    for k,results in before['grades'].items():
        for x,y in zip(results,after['grades'][k],strict=True):
            if x=='ok' and y!='ok':
                return -1
            gained += int(x!='ok' and y=='ok')
    if gained:
        return 1
    changes = [before['work'].get(k,0)-after['work'].get(k,0)
               for k in set(before['work'])|set(after['work'])]
    return int(any(changes) and min(changes)>=0)


def supported(base,alt,forward,reverse):
    # Moving toward the alternative must help in both state contexts.
    effect = contrast(dict(kind='batch',step=0,base=base,alt=alt,
                           swaps={'component':dict(forward=forward,reverse=reverse)}))
    paired = [k for k,v in effect['outcomes'].items() if v['paired'] and v['delta']>0]
    f,r = improvement(base,forward),improvement(reverse,alt)
    work = [k for k,n in base['work'].items()
            if forward['work'].get(k,0)<n and alt['work'].get(k,0)<reverse['work'].get(k,0)]
    return bool(f>0 and r>0 and (paired or work)),paired,work


class FullEngine:
    """One CP100 workspace with nonrecursive CP101 forks and CP102 intervention tests."""
    def __init__(self,horizon=294):
        self.horizon = horizon
        self.w = Workspace(learning='predictive',horizon=horizon)
        self.models = json.loads((ROOT/'CP101/model.json').read_text())['models']
        self.inputs,self.log = [],[]
        self.pending = None
        self.last = {}
        self.extra = Counter()
        self.output = hashlib.sha256()

    def __getattr__(self,key):
        return getattr(self.w,key)

    def enqueue(self,row):
        if not self.w.queue:
            self.rows = []
            self.inputs.append(self.rows)
            self.meter = Meter(self.w)
            self.receipt = Receipt()
            self.forked = None
            self.before = self.meter.read()
        elif self.receipt.steps:
            raise ValueError('finish the current batch before adding requests')
        self.rows.append(deepcopy(row))
        return self.w.enqueue(row)

    def step(self):
        event = self.meter.step()
        self.receipt.add(event)
        self.output.update(json.dumps(event,sort_keys=True).encode())
        route = event['metrics']['cp98']['route']
        if self.pending is None and self.forked is None and 'next' in route and self.w.queue:
            other = Meter(opposite(self.w,event['kind']))
            self.forked = (other,self.meter.read(),other.read(),dict(route))
        if not self.w.queue:
            if self.pending is not None:
                self.validate()
            elif self.forked:
                self.explore()
            else:
                self.log.append(dict(phase='collect',steps=self.receipt.steps))
            self.meter = self.forked = None
        return event

    def explore(self):
        other,start,initial,route = self.forked
        while other.queue:
            other.step()
            self.extra['branch_steps'] += 1
        check_inputs(self.w,other)
        early = delta(delta(start,self.meter.read()),delta(initial,other.read()))
        forecasts = {k:v[0] for k,v in predict(self.w.a,self.models,[early]).items()}
        # CP101 only directs the experimental budget. Do not assume that a
        # predicted change in any named metric is good or bad.
        budget = 3 if any(forecasts.values()) else 1
        left,right = clone(self.w),other.w
        parts = groups(left,right)
        names = sorted(parts,key=lambda k:(self.last.get(k,-1),k))[:budget]
        self.pending = (left,right,{n:parts[n] for n in names},forecasts)
        self.log.append(dict(phase='forecast',choice=route,early=early,forecast=forecasts,
                             eligible=list(parts),tests=names,steps=self.receipt.steps))

    def validate(self):
        left,right,parts,forecasts = self.pending
        base = self.receipt.summary()
        alt_w = clone(right)
        alt_receipt,alt_totals = replay(alt_w,self.rows)
        self.extra['validation_steps'] += alt_receipt.steps
        check_inputs(self.w,alt_w)
        alt = alt_receipt.summary()
        actual = delta(delta(self.before,self.meter.read()),alt_totals)
        tested = {}
        winner = None
        for name,paths in parts.items():
            forward,reverse = transplant(left,right,paths),transplant(right,left,paths)
            f,_ = replay(forward,self.rows)
            r,_ = replay(reverse,self.rows)
            self.extra['intervention_steps'] += f.steps+r.steps
            check_inputs(self.w,forward)
            check_inputs(self.w,reverse)
            ok,gains,savings = supported(base,alt,f.summary(),r.summary())
            tested[name] = dict(forward=f.summary(),reverse=r.summary(),supported=ok,
                                paired_gains=gains,paired_savings=savings)
            self.last[name] = len(self.log)
            if ok and (winner is None or improvement(winner[2],f.summary())>0):
                winner = name,forward,f.summary()
        accepted = None
        if winner:
            accepted,forward,_ = winner
            # Keep the public journal, job identifiers and past answers. Take
            # the tested continuation as a unit so new policy clocks agree.
            self.w = transplant(self.w,forward,ALL_STATE)
        self.log.append(dict(phase='validate',base=base,alternative=alt,tests=tested,
                             accepted=accepted,steps=self.receipt.steps,
                             observed={k:(actual.get(k,0)>0)-(actual.get(k,0)<0) for k in forecasts}))
        self.pending = None

    def batch(self,rows):
        for row in rows:
            self.enqueue(row)
        while self.w.queue:
            yield self.step()

    def report(self):
        return dict(log=self.log,extra=dict(self.extra),events=self.output.hexdigest(),
                    live_steps=sum(x['steps'] for x in self.log),
                    interventions=sum(len(x['tests']) for x in self.log if x['phase']=='validate'),
                    adopted=[x['accepted'] for x in self.log if x.get('accepted')])

    def save(self):
        if self.w.queue:
            raise ValueError('save between completed batches')
        # Preserve tuple/list distinctions in Python submissions across JSON.
        a = lab.Arena()
        return dict(format=FORMAT,horizon=self.horizon,batches=a.pack(a.datum(self.inputs)),
                    model=digest(self.models),receipt=digest(self.report()))

    @classmethod
    def restore(cls,data):
        if data.get('format')!=FORMAT:
            raise ValueError('expected integrated checkpoint')
        obj = cls(data['horizon'])
        if data['model']!=digest(obj.models):
            raise ValueError('consequence model changed')
        a = lab.Arena()
        for batch in a.value(a.unpack(data['batches'])):
            list(obj.batch(batch))
        if obj.save()!=data:
            raise ValueError('integrated replay mismatch')
        return obj


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('tasks',type=Path,nargs='?')
    p.add_argument('--state',type=Path)
    p.add_argument('--save',type=Path)
    p.add_argument('--batch-size',type=int,default=12)
    args = p.parse_args()
    if args.batch_size<1:
        p.error('batch size must be positive')
    engine = FullEngine.restore(json.loads(args.state.read_text())) if args.state else FullEngine()
    rows = json.loads(args.tasks.read_text()) if args.tasks else []
    if not isinstance(rows,list):
        p.error('expected a JSON array of requests')
    for i in range(0,len(rows),args.batch_size):
        for event in engine.batch(rows[i:i+args.batch_size]):
            print(json.dumps(event))
    if args.save:
        with NamedTemporaryFile('w',dir=args.save.parent,delete=False) as f:
            json.dump(engine.save(),f)
        Path(f.name).replace(args.save)
    print(json.dumps({k:v for k,v in engine.report().items() if k!='log'}))


if __name__=='__main__':
    main()
