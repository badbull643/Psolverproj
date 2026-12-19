"""Reproduce this experiment without rebuilding archived checkpoints."""
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def run(*args):
    return subprocess.check_output([sys.executable,*args],cwd=HERE)


if __name__=='__main__':
    run('-m','unittest','test_allocation','test_result')
    for script,expected in [('run_allocation.py','records.jsonl'),
                            ('check.py','summary.txt'),('confirm.py','followup.txt')]:
        if run(script)!=(HERE/expected).read_bytes():
            raise ValueError('mismatch in '+expected)
        print('reproduced',expected,flush=True)
