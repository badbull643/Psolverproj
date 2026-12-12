"""Build a small instrumented variation of the frozen search without changing the primary."""
from pathlib import Path
s=Path('proof.py').read_text().split('def main():')[0]
def change(a,b):
    global s
    assert s.count(a)==1
    s=s.replace(a,b)
change('V,T,_=rows[0]', '''V,T,_=rows[0]
    z=ns()
    D=get_limits(L,R,O,C) if arm in ('need_degree_inv','need_root_inv') else []
    timing[1]+=ns()-z''')
change('z=ns();skip=cut(bag);', '''z=ns();skip=cut(bag)
                    if not skip and D and any(sum(u[j] for j in bag)<d for _,d,u in D):
                        C['degree_skip']+=1;skip=True
                    ''')
change('for a,l in sub(x):\n                if inv:', '''force=False
            if arm=='need_root_inv':
                force=any(max(sum(u[j] for j in x),sum(u[j] for j in y))<d for _,d,u in D)
                C['forced_splits']+=force
            for a,l in sub(x):
                if inv:''')
change("C['tries']+=1\n                        if b", "if force and op!=3:continue\n                        C['tries']+=1\n                        if b")
change('dict(expr=e,bad=None','dict(limits=D,expr=e,bad=None')
s+='\nfrom extra import get_limits,more\n'
Path('variation.py').write_text(s)
