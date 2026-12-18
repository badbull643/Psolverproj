"""Resume or start an experiment with user-supplied observations."""
import argparse,json
from pathlib import Path
from psolve.b_rebuild import Research
from psolve.b_revision import optimize
from psolve.b_lift import lift


def continue_search(s,limit,steps):
    used=0
    while steps is None or used<steps:
        if not s.step(limit=limit):
            before=len(s.bank)
            lift(s,budget=limit)
            if len(s.bank)==before: break
        used+=1
    return used


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--resume',type=Path)
    ap.add_argument('--input',type=Path)
    ap.add_argument('--out',type=Path,default=Path('state85.json'))
    ap.add_argument('--limit',type=int,default=30000)
    ap.add_argument('--steps',type=int)
    ap.add_argument('--revise',action='store_true')
    args=ap.parse_args()
    if not args.resume and not args.input: ap.error('provide --resume or --input')
    if args.limit<1 or (args.steps is not None and args.steps<0): ap.error('invalid budget')
    s=Research.load(json.loads(args.resume.read_text())) if args.resume else Research()
    if args.input: s.add(json.loads(args.input.read_text()))
    if len({len(x) for x,_,_ in s.pending}|{len(e[0]) for e in s.events})>1:
        ap.error('use a consistent observation count')
    if args.revise and s.bank:
        s.plan,records=optimize(s,3000)
        print('schedule replay work',sum(r[1] for r in records))
    actions=continue_search(s,args.limit,args.steps)
    tmp=args.out.with_suffix('.tmp')
    tmp.write_text(json.dumps(s.save(),separators=(',',':')))
    tmp.replace(args.out)
    print(actions,'actions,',len(s.bank),'models,',len(s.pending),'open')


if __name__=='__main__': main()
