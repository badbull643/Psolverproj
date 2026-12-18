"""Run without changing stored evidence. --full rebuilds CP85 in a temp copy."""
from pathlib import Path
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from retain import check, HERE, ROOT


def run(folder, *args, expected=None):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONPATH=str(folder/'full_engine'))
    data = subprocess.check_output([sys.executable,*args],cwd=folder,env=env)
    if expected and data != (HERE/expected).read_bytes():
        raise ValueError('Replay differs: '+expected)
    print('passed',*args,flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--full',action='store_true')
    args = parser.parse_args()
    check()
    run(ROOT/'CP85','-m','unittest','test_cp85')
    run(HERE/'pilot/CP86','-m','unittest')
    run(HERE,'-m','unittest','test_bridge','test_records')
    if args.full:
        run(HERE/'pilot','replay.py')
        run(HERE,'run.py',expected='results.jsonl')
        run(HERE,'check.py','results.jsonl',expected='summary.txt')
        with tempfile.TemporaryDirectory() as td:
            cp = Path(td)/'CP85'
            shutil.copytree(ROOT/'CP85',cp,ignore=shutil.ignore_patterns(
                'evidence85','__pycache__','*.log'))
            for step in ('cp85_experiment','verify_cp85','cp85_revision','cp85_fresh',
                         'cp85_long','cp85_lift','cp85_finish'):
                run(cp,step+'.py')
            run(cp,str(HERE/'sequences.py'),expected='sequence_results.jsonl')


if __name__=='__main__':
    main()
