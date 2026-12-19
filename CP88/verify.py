"""Run integration checks, optionally including the historical experiments."""
import argparse
from pathlib import Path
import subprocess
import sys

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--history', action='store_true')
args = parser.parse_args()
subprocess.run([sys.executable, '-m', 'unittest', '-v', 'test_psolver'], cwd=here.parent, check=True)
data = subprocess.check_output([sys.executable, 'measure.py'], cwd=here)
if data != (here/'measure.txt').read_bytes():
    raise ValueError('panel diagnostic changed')
print('Reproduced panel measurements')
if args.history:
    for path in ['verify.py','value/verify_value.py','allocation/verify_allocation.py','integrated/verify.py']:
        subprocess.run([sys.executable, 'CP86/'+path], cwd=here.parent, check=True)
    names = '''verify trial menu probe retention blind_trial crossover comparison_trial
        join_trial repair_compare transfer_trial transfer_checks routes learn_concept
        test_concept robustness grow distinguish_growth collisions select_growth
        growth_check self_edit blindspot request_edit edit_check editor_lab editor_test
        unresolved editor_adapt editor_retention editor_audit reuse_lab reuse_test
        reuse_extra reuse_audit campaign_trial continuation live_loop checkpoint_test'''
    for name in names.split():
        subprocess.run([sys.executable, name+'.py'], cwd=here/'lab', check=True, stdout=subprocess.DEVNULL)
        print(name, 'passed', flush=True)
