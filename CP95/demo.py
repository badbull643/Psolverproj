"""Evaluate the saved B probes on anonymous data, independent of search."""
import argparse
from experiment import measurements
from views import Arena, HERE, np, json, encode, raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=95800)
    parser.add_argument('values', nargs='*', type=int, default=[3, 3, 7, 2, 2, 2])
    args = parser.parse_args()
    if not 1 <= len(args.values) <= 512 or any(abs(v) >= 2**30 for v in args.values):
        parser.error('use 1 to 512 integers with absolute value below 2**30')
    a = Arena()
    saved = json.loads((HERE/'results.json').read_text())
    _, *probes = a.unpack(saved['state']).args
    matrix = np.array([args.values], dtype=np.int64)
    changed, _, _ = encode(a, matrix, args.seed, 'private')
    print('Original', matrix[0].tolist())
    print('Recoded and reordered', changed[0].tolist())
    before, after = [measurements(probes, m)[0] for m in (matrix, changed)]
    for p, x, y in zip(probes, before, after, strict=True):
        print(raw(p), int(x), int(y))
    assert np.array_equal(before, after)


if __name__ == '__main__':
    main()
