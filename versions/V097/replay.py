"""V97 replay: python replay.py — standard library only. Checks the frozen attempts' fingerprint and re-runs the small cases."""
import os, hashlib, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
h = hashlib.sha256(open(os.path.join(here, "ATTEMPTS_FROZEN.md"), "rb").read()).hexdigest()
assert h == open(os.path.join(here, "ATTEMPTS_FROZEN.sha256")).read().split()[0] == "ffd756905dc4c701b3070d5bda000385d6da647ef047c57b126678f413a44f07"
print(subprocess.run([sys.executable, os.path.join(here, "code", "small_cases.py")], capture_output=True, text=True, check=True).stdout.strip())
print("REPLAY PASSED: frozen attempts unchanged since fingerprinting; small cases reproduce")
