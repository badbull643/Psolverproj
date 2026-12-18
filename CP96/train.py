"""Joint synthesis of a partition, class priority, and expansion quota."""
from random import Random
from abstract import (Arena, HERE, Bench, LIMIT, dataset, learned, inspect, raw, size,
                      json, np, evaluate, inputs_used, schedule, charge, expressions)

HORIZON = 36
SEEDS = tuple(range(960000,960008))


def proposals(a, pool, data, charges):
    # Share equal output columns, keeping the cheapest description.
    columns = {}
    for expr in expressions(a, tuple(data), 96001, 1):
        names = inputs_used(expr)
        if not names:
            continue
        def run(node):
            if node.kind == 'atom':
                return np.int64(node.atom) if type(node.atom) is int else arrays[node.atom]
            from views import apply_op
            return apply_op(node.op, *map(run, node.args))
        arrays = {k:np.asarray(data[k], dtype=np.int64) for k in names}
        v = run(expr)
        if v.min() == v.max():
            continue
        k = v.tobytes()
        cost = sum(charges[name] for name in names) + size(expr)*len(pool)
        if k not in columns or columns[k][0] > cost:
            columns[k] = cost, expr, tuple(map(int,v))
    return [(p, vals) for _,p,vals in columns.values()]


class Training:
    def __init__(self, bench, charges):
        self.bench = bench
        self.charges = charges
        self.n = len(bench.pool)
        self.orders = [Random(s).sample(range(self.n), self.n) for s in SEEDS]
        # All target outcomes are private to the scoring function.
        truth = [[bench.trial(task, i)[:2] for i in range(self.n)] for task in bench.tasks]
        self.ok, self.reads = np.array(truth, dtype=np.int64).transpose(2,0,1)
        self.cache = {}
        self.minimum = self.score(self.orders, 0)[1]

    def score(self, orders, prep):
        idx = np.array([order[:LIMIT] for order in orders])
        ok = self.ok[:,idx]
        hits = ok.any(axis=2)
        solved = int(hits.sum())
        count = np.where(hits, ok.argmax(axis=2)+1, LIMIT)
        work = int(((self.reads[:,idx]+1)*(np.arange(LIMIT)<count[:,:,None])).sum())
        per_solve = (work + prep*len(self.bench.tasks)*len(orders)/HORIZON)/max(1,solved)
        return per_solve, solved, work

    def test(self, key, labels, priority, quota):
        tag = key, priority, quota
        if tag not in self.cache:
            orders = []
            for deploy in self.orders:
                order, rounds = schedule(labels, deploy, priority, quota)
                orders.append(order)
            costs = charge(self.bench.pool,key,self.charges,labels,priority,quota,rounds)
            price, solved, work = self.score(orders, sum(costs.values()))
            self.cache[tag] = (max(0, self.minimum-solved),price,-solved,work)
        return self.cache[tag]


def fit(a, bench, probes):
    data, charges = inspect(bench.pool, probes)
    keys = proposals(a, bench.pool, data, charges)
    market = Training(bench, charges)
    policies = expressions(a, ('key','count'), 96002, 1)
    rng = Random(96003)
    print('keys',len(keys),'policies',len(policies),flush=True)
    # The flat control receives the same key language and stable tie order.
    flat = None
    trials = []
    for key, labels in keys:
        orderings = [sorted(order, key=labels.__getitem__) for order in market.orders]
        prep = (sum(size(p) for p in bench.pool) + sum(charges[k] for k in inputs_used(key))
                + market.n*(size(key)+market.n.bit_length()))
        price, solved, work = market.score(orderings, prep)
        score = max(0,market.minimum-solved),price,-solved,work
        if flat is None or score < flat[0]:
            flat = (score,key)
        for _ in range(3):
            p,q = rng.choices(policies,k=2)
            trials.append((market.test(key,labels,p,q),key,labels,p,q))
    # Retain different membership patterns, then resample rule pairs.
    shortlist = {}
    for score,key,labels,p,q in sorted(trials,key=lambda x:x[0]):
        ids = {}
        pattern = tuple(ids.setdefault(v,len(ids)) for v in labels)
        shortlist.setdefault(pattern,(key,labels,p,q))
        if len(shortlist)==24:
            break
    for key,labels,p,q in shortlist.values():
        for candidate in rng.sample(policies, min(100,len(policies))):
            for x,y in ((candidate,q),(p,candidate)):
                trials.append((market.test(key,labels,x,y),key,labels,x,y))
    score,key,labels,p,q = min(trials,key=lambda x:x[0])
    result = dict(keys=len(keys), policies=len(policies), tested=len(market.cache),
                  minimum=market.minimum, score=score, flat_score=flat[0],
                  rule=[raw(x) for x in (key,p,q)], flat=raw(flat[1]),
                  classes=len(set(labels)), state=a.pack(a.call('cp96',key,p,q,flat[1])))
    return result


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    a=Arena()
    cal, small, _=dataset(a)
    out=fit(a,Bench(a,cal.tasks+small.tasks,cal.pool),learned(a))
    print({k:v for k,v in out.items() if k!='state'})
    content=json.dumps(out,separators=(',',':'))+'\n'
    path=HERE/'model.json'
    if args.verify:
        if path.read_text()!=content:
            raise ValueError('training mismatch')
    else:
        path.write_text(content)
