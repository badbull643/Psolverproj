"""Verify integrated CP86 alone, including both studies and full replay."""
import json, subprocess, sys, tempfile
from pathlib import Path
from inspect_run import verify_record, check, Arena, status, ARMS
from followup import panel

HERE=Path(__file__).resolve().parent


def replay(script,*args):
    return subprocess.check_output([sys.executable,script,*map(str,args)],cwd=HERE)


def main():
    replay('-m','unittest','test_integrated')
    before=(HERE/'records.json').read_bytes()
    check(replay('experiment.py')==before)
    record=json.loads(before)
    verify_record(record)
    check(replay('inspect_run.py','records.json')==(HERE/'summary.txt').read_bytes())
    after=(HERE/'followup.json').read_bytes()
    check(replay('followup.py')==after)
    results=json.loads(after)
    batch=panel()
    check(set(results)==set(ARMS))
    print('follow-up | arm ok wrong overflow miss work gained lost vs shared')
    baseline={i for i,r in enumerate(results['shared']) if r['status']=='ok'}
    for arm,rows in results.items():
        check(len(rows)==len(batch)==120)
        for item,row in zip(rows,batch):
            check([item['family'],item['name']]==list(row[:2]))
            check(0<=item['work']<=record['cap'])
            p=Arena().unpack(item['program']) if item['program'] else None
            check(status(p,row)==item['status'])
        solved={i for i,r in enumerate(rows) if r['status']=='ok'}
        print(arm,*(sum(r['status']==s for r in rows) for s in ('ok','wrong','overflow','miss')),
              sum(r['work'] for r in rows),len(solved-baseline),len(baseline-solved))
    with tempfile.TemporaryDirectory() as tmp:
        state=Path(tmp)/'state.json'
        first=replay('solve.py','examples.json','--state','records.json','--save',state)
        check(first==replay('solve.py','examples.json','--state',state))
        check(json.loads(first.splitlines()[0])['predictions']==[21])
    print('verified both studies and portable state')


if __name__=='__main__':
    main()
