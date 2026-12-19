"""Time actual CP88 checks with no cross-request outcome cache."""
from statistics import mean, median
from time import perf_counter_ns
from abstract import Arena, Bench, Random, dataset, decode_partition, json
from check import prepare, load_model
from transfer import restore, use


def main():
    a = Arena()
    _, _, test = dataset(a)
    pool = test.pool
    key, p, q, _ = load_model(a)
    labels, _, _ = restore(a, pool)
    times = {k: [] for k in ('incoming', 'reset', 'build', 'reuse')}
    # The equation pool, compiled terms and Python process are shared. Each
    # timed invocation uses a fresh trial cache. Randomize run order by seed.
    for i in range(-1, 24):
        rng = Random(961000+i)
        incoming = rng.sample(range(len(pool)), len(pool))
        for arm in rng.sample(list(times), len(times)):
            start = perf_counter_ns()
            if arm == 'build':
                graph, _ = prepare(a, pool, key)
                order, _ = use(pool, decode_partition(graph, pool), p, q, incoming)
            elif arm == 'reuse':
                order, _ = use(pool, labels, p, q, incoming)
            else:
                order = incoming if arm == 'incoming' else list(range(len(pool)))
            score = Bench(a, test.tasks, pool).run(order)[0]
            elapsed = (perf_counter_ns()-start)/1e6
            if i >= 0:
                if arm in ('reuse', 'build'):
                    assert score['solved'] == 36
                times[arm].append(elapsed)
    print(json.dumps({k:dict(mean_ms=mean(v),median_ms=median(v),samples_ms=v)
                      for k,v in times.items()},separators=(',', ':')))


if __name__ == '__main__':
    main()
