"""CP88. One event-sourced B workspace for bounded discovery."""
import argparse
import json
import os
import sys
from collections import deque, defaultdict
from pathlib import Path
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT/'CP88/lab'), str(ROOT/'CP86/integrated')]
import lab
import conversion
import compare_b
import continuous as finite
from continue_lab import task_from_json
from live_loop import ActiveWorld
import campaign
import engine
from psolve import b_rebuild as sequence

TARGET = dict(fit='outputs', separate='other', panel='labels', integer='outputs',
              sequence='forecast', equality='goal', relation='goal', compare='right')


def require(ok, message='invalid request'):
    if not ok:
        raise ValueError(message)


def grid(t):
    n = len(t)
    require(n and all(len(row) == n and all(type(x) is int and 0 <= x < n for x in row)
                      for row in t), 'expected closed operation table')
    return tuple(map(tuple, t))


def natural(n):
    require(type(n) is int and n > 0, 'expected a positive integer')
    return n


class Workspace:
    def __init__(self, arm='shared', numeric='both', prior=None, learning='off', horizon=1):
        require(numeric in campaign.ARMS)
        self.session = finite.Session.restore(prior) if prior is not None else finite.Session(lab.Arena(), arm, [], bare=True)
        self.a = a = self.session.a
        self.config = a.call('config', a.atom(self.session.arm), a.atom(numeric),
                             a.unpack(prior) if prior else a.atom(None), self.session.seed)
        self.learning = None
        self.controller = None
        if learning == 'predictive':
            from CP100.evaluator import Predictive
            self.learning = Predictive(a, natural(horizon))
        elif learning == 'adaptive':
            from CP99.router import Router
            self.learning = Router(a, natural(horizon))
        elif learning != 'off':
            from CP98.core import Learner, MODES
            require(learning in MODES, 'invalid CP98 mode')
            self.learning = Learner(a, learning, natural(horizon))
        self.numbers = campaign.Campaign(a)
        self.numeric = numeric
        self.series = sequence.Research()
        self.votes = defaultdict(list)
        self.successes = []
        self.proofs = []
        self.queue = deque()
        self.journal = []
        self.next_id = 0
        while self.session.todo:
            t = self.session.todo.popleft()
            f, v = map(a.value, t.args)
            self.enqueue(dict(kind=t.op, table=f, **{TARGET[t.op]:v}))

    def enqueue(self, row, parent=None):
        a = self.a
        data = dict(row)
        k = data.pop('kind')
        require(k in TARGET, 'unknown problem kind')
        wanted = data.pop(TARGET[k])
        self.next_id += 1
        problem = a.call('problem', a.datum(data), a.call(k, a.datum(wanted)))
        job = a.call('job', a.atom(self.next_id), a.atom(parent), problem)
        self.queue.append(job)
        self.journal.append(a.call('submit', job))
        return self.next_id

    def row(self, job):
        given, goal = job.args[2].args
        return dict(self.a.value(given), kind=goal.op,
                    **{TARGET[goal.op]:self.a.value(goal.args[0])})

    def finite_step(self, row, job):
        s, a = self.session, self.a
        task = task_from_json(a, row)
        # Resume only this job. Another submission of the same B problem
        # may already have succeeded, including in the reset control.
        previous = [e.args[-1] for e in self.journal if e.op == 'result' and e.args[0] is job]
        size = natural(row.get('slice', 96))
        require(size <= finite.LIMIT)
        rounds = natural(row.get('slices', 3))
        s.todo.append(task)
        if self.controller is None:
            e = s.step(bool(previous), size, history=previous)
        else:
            with self.controller.monitor():
                e = s.step(bool(previous), size, history=previous, learner=self.controller)
        answer = e.args[3]
        stats = a.value(e.args[4])
        if answer is not a.atom(None):
            require(finite.audit(a, task, answer))
            return 'verified', lab.raw(answer), stats, e
        count = 1 + len(previous)
        if len(e.args[1].args) == size and count < rounds:
            self.queue.append(job)
            return 'continue', None, stats, e
        return 'miss', None, stats, e

    def panel(self, row, job):
        a = self.a
        tables = list(map(grid, row['tables']))
        labels = row['labels']
        require(tables and len(tables) == len(labels) and len(set(map(len, tables))) == 1)
        require(all(type(y) in (int, bool) and y in (0, 1) for y in labels))
        mask = sum(y << i for i, y in enumerate(labels))
        w = ActiveWorld(a, tables)
        seed = self.session.seed
        _, _, initial = w.ask(seed, mask)
        for e in self.session.events:
            t = e.args[3]
            if t.op == 'A':
                w.observe(t)
        queries, groups, err = w.ask(seed, mask)
        stats = dict(initial=initial, ambiguity=err, mixed=groups, replay=dict(w.m))
        if err:
            # Each conflict gets one continuation chain per parent. Other jobs
            # keep their queue position while the new evidence is pending.
            children = [x.args[0] for x in self.journal if x.op == 'submit'
                        and x.args[0].args[1] is job.args[0]]
            used = {x.args[2] for x in children}
            if len(used) < natural(row.get('questions', 4)):
                for q in queries:
                    i, j = (x.atom for x in q.args[1:])
                    child = dict(table=tables[i], slice=row.get('slice', 96),
                                 slices=row.get('slices', 3))
                    problem = a.call('problem', a.datum(child), a.call('separate', a.datum(tables[j])))
                    if problem in used:
                        continue
                    stats['child'] = self.enqueue(dict(child, kind='separate', other=tables[j]),
                                                  job.args[0].atom)
                    stats['pair'] = [i, j]
                    return 'waiting', None, stats, q
            return 'ambiguous', None, stats, a.seq(*queries)

        # A truth column is represented by one actual law. Equal columns on
        # this sample need not agree on future tables.
        columns = {}
        for law in w.laws(seed):
            bits = w.mask[law]
            if bits not in (0, w.full):
                columns.setdefault(bits, law)
        xs = [[(bits >> i) & 1 for bits in columns] or [0] for i in range(len(tables))]
        stats['columns'] = len(columns)
        status, program, work, receipt = self.integer(dict(inputs=xs, outputs=list(map(int, labels)),
                                                          cap=row.get('cap', 1600)))
        stats.update(work)
        laws = list(columns.values())
        if program is not None:
            for f, y in zip(tables, labels):
                values = [int(finite.interpret(t, f)) for t in laws] or [0]
                require(engine.run(receipt.args[-1], values) == y, 'panel replay failed')
        return status, dict(program=program, laws=list(map(lab.raw, laws))), stats, a.call(
            'classifier', a.seq(*laws), receipt)

    def integer(self, row):
        a = self.a
        t = engine.goal(a, row['inputs'], row['outputs'])
        s = self.numbers.solve(t, natural(row.get('cap', 1600)), self.numeric, learner=self.controller)
        work = dict(work=s.spent, rules=len(s.library.args), counts=dict(s.count))
        if s.answer is None:
            return 'miss', None, work, s.receipt()
        require([engine.run(s.answer, x) for x in row['inputs']] == list(row['outputs']))
        self.successes.append((t, s.answer))
        self.numbers.library = engine.acquire(a, self.successes)
        if self.numeric in ('both', 'policy'):
            for features, vote in s.reflections():
                self.votes[features].append(vote)
            self.numbers.reflect(self.votes, s.cap)
            ref = self.numbers.reflection
            work['reflection_work'] = ref.args[1].args[5].atom if ref.op == 'reflection' else 0
        return 'verified', lab.raw(s.answer), work, s.receipt()

    def dispatch(self, row, job):
        a = self.a
        k = row.pop('kind')
        if k in ('fit', 'separate'):
            return self.finite_step(dict(row, kind=k), job)
        if k == 'panel':
            return self.panel(row, job)
        if k == 'integer':
            return self.integer(row)
        if k == 'compare':
            x, y = map(a.datum, (row['left'], row['right']))
            c = compare_b.compare(a, x, y)
            return 'compared', dict(identical=x is y, paths=[a.value(d.args[0]) for d in c.args[3].args],
                                    conflicts=a.value(c.args[4])), {}, c
        cap = natural(row.pop('cap', 90000 if k == 'sequence' else 128))
        if k == 'sequence':
            r = self.series
            data = tuple(row['prefix'])
            count = natural(row['forecast'])
            before, cost = len(r.bank), r.cost
            r.add([data])
            if self.controller is None:
                r.step(cap)
            else:
                prior = r.plan
                options = prior[1:]
                perm, handle = self.controller.menu([a.datum(t) for t in options])
                r.plan = ('chain', *(options[i] for i in perm))
                changes = len(r.changes)
                r.step(cap)
                matched = r.events[-1][-1]
                if len(r.changes) == changes or not r.changes[-1][4]:
                    r.plan = prior
                if matched is not None:
                    for i in perm:
                        self.controller.attempt(handle, i, options[i] == matched, 1)
                        if options[i] == matched:
                            break
            # The outer queue owns unsolved requests.
            r.pending.clear()
            stats = dict(work=r.cost-cost, version=before)
            if len(r.bank) == before:
                return 'miss', None, stats, a.datum(r.events[-1])
            model = r.bank[-1]
            require(sequence.run(model, r.bank, len(data)) == data)
            try:
                future = sequence.run(model, r.bank, len(data)+count)[len(data):]
            except (OverflowError, ZeroDivisionError):
                return 'forecast_failed', None, stats, a.datum(model)
            return 'conjecture', future, stats, a.datum(model)
        if k == 'relation':
            conversion.validate(row)
            for b in reversed(self.proofs):
                try:
                    cert = conversion.replay(a, b, row)
                except ValueError:
                    continue
                return 'proved', cert, dict(reused=True), b
            cert, spent = conversion.solve(row, cap, learner=self.controller)
            if cert is not None:
                self.proofs.append(conversion.learn(a, row, cert))
            return 'proved' if cert is not None else 'miss', cert, dict(expansions=spent), a.datum(cert)
        def holes(t):
            return {u.atom for _, u in lab.sites(lab.make(a, t)) if lab.hole(u)}
        require(not holes(row['start']) and all(holes(x) == holes(y) for x,y in row['rules']))
        if self.controller is None:
            rec = lab.search(row, 'fair', cap)
        else:
            perm, handle = self.controller.menu([a.datum(rule) for rule in row['rules']])
            rec = lab.search(row, 'fair', cap, rule_order=perm)
            used = {step[0] for step in rec['steps'] or []}
            if rec['attempts']:
                for i in perm:
                    self.controller.attempt(handle, i, i in used, rec['expansions'])
        ok = rec['steps'] is not None
        if ok:
            lab.audit(row, rec)
        return 'proved' if ok else 'miss', rec if ok else None, dict(expansions=rec['expansions']), a.datum(rec)

    def step(self):
        a = self.a
        job = self.queue.popleft()
        row = self.row(job)
        kind = row['kind']
        adaptive = self.learning and self.learning.mode in ('adaptive','predictive')
        if adaptive:
            self.controller = self.learning.prepare(self,kind)
        elif self.learning:
            self.controller = self.learning.begin(kind)
        status, answer, stats, evidence = self.dispatch(row, job)
        if adaptive:
            stats['cp98'] = self.learning.complete(job,kind,status,stats)
            self.controller = None
        elif self.learning:
            stats['cp98'] = self.learning.finish(job,kind,status)
            self.controller = None
        self.journal.append(a.call('result', job, a.atom(status), a.datum(answer), a.datum(stats), evidence))
        if job.args[1].atom is not None and status != 'continue':
            parent = next(e.args[0] for e in self.journal if e.op == 'submit'
                          and e.args[0].args[0] is job.args[1])
            self.queue.append(parent)
        return dict(id=job.args[0].atom, parent=job.args[1].atom, kind=kind,
                    status=status, answer=answer, metrics=stats)

    def predict(self, source, tables):
        result = next((e for e in self.journal if e.op == 'result' and
                       e.args[0].args[0].atom == source and e.args[1].atom == 'verified'
                       and e.args[-1].op == 'classifier'), None)
        require(result is not None, 'expected a verified panel id')
        laws, receipt = result.args[-1].args
        for f in map(grid, tables):
            xs = [int(finite.interpret(t, f)) for t in laws.args] or [0]
            yield engine.run(receipt.args[-1], xs)

    def save(self):
        a = self.a
        parts = (self.config, a.seq(*self.journal), a.seq(*self.queue), self.numbers.library,
                 self.numbers.method, self.numbers.reflection, a.unpack(self.series.save()))
        if self.learning:
            return a.pack(a.call('psolver/v2', *parts, self.learning.snapshot()))
        return a.pack(a.call('psolver/v1', *parts))

    @classmethod
    def restore(cls, wire):
        # Replay externally submitted jobs and scheduler ticks only. The
        # generated questions, answers, costs and remaining queue must match.
        a = lab.Arena()
        root = a.unpack(wire)
        require(root.op in ('psolver/v1','psolver/v2'), 'expected psolver checkpoint')
        config, log, *_ = root.args
        arm, numeric, prior, _ = config.args
        mode,horizon = 'off',1
        if root.op == 'psolver/v2':
            saved = root.args[-1]
            require(saved.op in ('cp98','cp99','cp100'), 'expected learning state')
            mode,horizon = (x.atom for x in saved.args[:2])
        obj = cls(arm.atom, numeric.atom, None if prior is a.atom(None) else a.pack(prior),
                  mode, horizon)
        for e in log.args[len(obj.journal):]:
            job = e.args[0]
            if e.op == 'submit' and job.args[1].atom is None:
                given, goal = job.args[2].args
                obj.enqueue(dict(a.value(given), kind=goal.op, **{TARGET[goal.op]:a.value(goal.args[0])}))
            elif e.op == 'result':
                obj.step()
        require(obj.save() == wire, 'checkpoint replay mismatch')
        return obj


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tasks', type=Path, nargs='?')
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--state', type=Path)
    source.add_argument('--import-finite', type=Path)
    parser.add_argument('--save', type=Path)
    parser.add_argument('--steps', type=int)
    parser.add_argument('--learning', choices=('off','frozen','isolated','shared','adaptive','predictive'))
    parser.add_argument('--horizon', type=int, help='anticipated number of requests for CP93')
    parser.add_argument('--arm', choices=finite.ARMS)
    parser.add_argument('--numeric', choices=campaign.ARMS)
    parser.add_argument('--predict', type=int, help='panel id, tasks file contains bare tables')
    args = parser.parse_args()
    if args.steps is not None and args.steps < 0:
        parser.error('steps must be nonnegative')
    if args.state:
        if args.arm or args.numeric or args.learning or args.horizon is not None:
            parser.error('saved controls cannot be overridden')
        w = Workspace.restore(json.loads(args.state.read_text()))
    else:
        if args.import_finite and args.arm:
            parser.error('imported memory already has a retrieval arm')
        prior = json.loads(args.import_finite.read_text()) if args.import_finite else None
        w = Workspace(args.arm or 'shared', args.numeric or 'both', prior,
                      args.learning or 'off', args.horizon if args.horizon is not None else 1)
    batch = json.loads(args.tasks.read_text()) if args.tasks else []
    require(type(batch) is list, 'expected a JSON array')
    if args.predict is not None:
        require(args.tasks and args.state and not args.save and args.steps is None)
        print(json.dumps(dict(predictions=list(w.predict(args.predict, batch)))))
        return
    for row in batch:
        w.enqueue(row)
    n = 0
    while w.queue and (args.steps is None or n < args.steps):
        print(json.dumps(w.step()))
        n += 1
    if args.save:
        with NamedTemporaryFile('w', dir=args.save.parent, delete=False) as temp:
            json.dump(w.save(), temp)
        os.replace(temp.name, args.save)
    print(json.dumps(dict(steps=n, pending=len(w.queue), finite_events=len(w.session.events),
                          integer_solutions=len(w.successes), sequences=len(w.series.bank))))


if __name__ == '__main__':
    main()
