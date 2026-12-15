"""Check each term encoding against its V104 encoding by evaluating both at small parameter values."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from psolve.spec import Spec
from psolve.evaluate import answer, shutdown
def norm(v):
    if isinstance(v, (list, tuple, set, frozenset)): return sorted(map(str, v))
    return str(v)
def main():
    T = '/home/claude/v105dev/encodings_T'; V = '/home/claude/v104work/encodings_S'
    for f in sorted(os.listdir(T)):
        pid = f[:-3]; st = Spec(os.path.join(T, f)); sv = Spec(os.path.join(V, f))
        if st.outside: print(pid, 'outside (both)' if sv.outside else 'MISMATCH outside'); continue
        if st.kind != sv.kind: print(pid, 'KIND MISMATCH', st.kind, sv.kind); continue
        res = []
        for small in (2, 3, 4):
            P = {k: (min(v, small) if isinstance(v, int) and not isinstance(v, bool) else v) for k, v in st.params.items()}
            if st.kind == 'value': P = st.params
            a, b = answer(st, P, 20), answer(sv, P, 20)
            same = a['status'] == b['status'] and (a['status'] != 'done' or norm(a['value']) == norm(b['value']))
            res.append(('ok' if same else f"DIFF {a['status']}:{norm(a.get('value'))} vs {b['status']}:{norm(b.get('value'))}") + f'@{small}')
            if st.kind == 'value': break
        shutdown()
        print(pid, st.kind, ' '.join(res))
if __name__ == '__main__': main()
