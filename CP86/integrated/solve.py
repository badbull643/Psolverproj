"""Example-table CLI using the frozen CP86 runtime. Only load trusted B snapshots."""
import argparse
import json
from pathlib import Path
from engine import goal, run
from campaign import Campaign, ARMS
from inspect_run import expression


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('input',type=Path,help='JSON with optional train and required queries arrays')
    parser.add_argument('--state',type=Path,help='trusted saved state or experiment record')
    parser.add_argument('--save',type=Path,help='new output file for frozen B state')
    parser.add_argument('--arm',choices=ARMS)
    parser.add_argument('--cap',type=int,default=1600)
    args=parser.parse_args()
    data=json.loads(args.input.read_text())
    if args.state:
        raw=json.loads(args.state.read_text())
        c=Campaign.load(raw.get('state',raw))
    else:
        c=Campaign()
    def encode(item):
        return goal(c.a,item['inputs'],item['outputs'])
    if data.get('train'):
        if args.state:
            parser.error('training starts a new campaign, omit --state')
        c.train([encode(row) for row in data['train']],args.cap)
    if args.arm:
        c.selected=args.arm
    for i,q in enumerate(data['queries']):
        s=c.solve(encode(q),args.cap)
        predictions=[]
        if s.answer is not None:
            for row in q.get('predict',[]):
                if len(row)!=len(s.xs[0]) or any(type(x) is not int or abs(x)>=2**128 for x in row):
                    parser.error('prediction input has the wrong width or a non-bounded integer')
                try:
                    predictions.append(run(s.answer,row))
                except OverflowError:
                    predictions.append(None)
        print(json.dumps(dict(index=i,arm=c.selected,work=s.spent,
                       program=expression(s.answer) if s.answer else None,
                       result='example fit' if s.answer else 'unresolved',
                       predictions=predictions,counts=dict(s.count))))
    if args.save:
        with args.save.open('x') as f:
            json.dump(c.save(),f)


if __name__=='__main__':
    main()
