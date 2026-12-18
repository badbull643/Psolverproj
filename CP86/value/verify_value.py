"""Run from any directory. --full regenerates the baseline and the new evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

VALUE = Path(__file__).resolve().parent
sys.path.insert(0,str(VALUE.parent))
from retain import HERE, ROOT, rows
from verify import run


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--full',action='store_true')
    args = parser.parse_args()
    subprocess.run([sys.executable,str(HERE/'verify.py')],check=True,cwd=ROOT)
    old = rows(HERE/'features.tsv')
    new = rows(VALUE/'features.tsv')
    if len(new)!=6 or len({r['id'] for r in old+new})!=len(old)+len(new):
        raise ValueError('capability inventory')
    for path, digest in json.loads((VALUE/'pins.json').read_text()).items():
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise ValueError('changed evidence or baseline: '+path)
    print(len(old)+len(new),'tracked capability entries',flush=True)
    run(VALUE,'-m','unittest','test_value')
    run(VALUE,'report.py','records.jsonl',expected='value/summary.txt')
    if args.full:
        run(HERE/'pilot','replay.py')
        run(HERE,'run.py',expected='results.jsonl')
        run(HERE,'check.py','results.jsonl',expected='summary.txt')
        with tempfile.TemporaryDirectory() as tmp:
            cp = Path(tmp)/'CP85'
            shutil.copytree(ROOT/'CP85',cp,ignore=shutil.ignore_patterns(
                'evidence85','__pycache__','*.log'))
            for step in ('cp85_experiment','verify_cp85','cp85_revision','cp85_fresh',
                         'cp85_long','cp85_lift','cp85_finish'):
                run(cp,step+'.py')
            run(cp,str(HERE/'sequences.py'),expected='sequence_results.jsonl')
            run(cp,str(VALUE/'audit.py'))
            run(cp,str(VALUE/'study.py'),expected='value/records.jsonl')


if __name__=='__main__':
    main()
