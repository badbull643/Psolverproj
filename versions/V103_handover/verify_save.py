"""Verify the new-chat master save point. Standard library only.
python verify_save.py            manifest, archive and engine fingerprints, guide unchanged, direction extended only
python verify_save.py --replay   also replays the olympiad records
python verify_save.py --deep     also unzips the archived V103 master and runs its own replay
"""
import hashlib, os, sys, zipfile, tempfile, subprocess
root = os.path.dirname(os.path.abspath(__file__))
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

lines = [l.split(None, 1) for l in open(os.path.join(root, 'SHA256SUMS.txt')).read().splitlines() if l.strip()]
for h, p in lines:
    assert sha(os.path.join(root, p.strip())) == h, f"hash mismatch: {p}"
print(f"Verified manifest: {len(lines)} files")

arch = os.path.join(root, 'Archive', 'Shape_of_a_Problem_V103_Master.zip')
assert sha(arch) == '5952c6f2b7a03cc4189df4e48774d96f1fb0d7f09b6a2fbdf1bbfea134f5f384', "archived V103 master changed"
with zipfile.ZipFile(arch) as z:
    old_guide = z.read('RESEARCH_STRATEGY_GUIDE.md'); old_dir = z.read('RESEARCH_DIRECTION.md'); n = len(z.namelist())
assert open(os.path.join(root, 'RESEARCH_STRATEGY_GUIDE.md'), 'rb').read() == old_guide, "guide changed"
assert open(os.path.join(root, 'RESEARCH_DIRECTION.md'), 'rb').read().startswith(old_dir), "direction not extended only"
print(f"Verified archived V103 master: {n} entries; guide unchanged; direction extended only")

eng = os.path.join(root, 'Code', 'Olympiad_engine', 'olympiad_engine.py')
assert sha(eng) == 'c8083d100569fa1593fcf70545e71455cf9181fc512c3b44f496d456b8f6cf1f', "olympiad engine differs from the frozen one"
out = os.path.join(root, 'Code', 'Olympiad_engine', 'bmo1_2027_engine_output.json')
assert sha(out) == '546285673f3516206e0094812219cad9a55b4da92a70565edebdcca39aad69f2', "engine output record changed"
att = os.path.join(root, 'Olympiad_Test', 'ATTEMPT.md')
assert sha(att) == 'e2e672e2b347210f7221fa6e7213901613f8f42fad1932e38027841cdc809b9a', "P1 attempt changed after freezing"
print("Verified frozen olympiad engine, its output record and the frozen P1 attempt")

if '--replay' in sys.argv or '--deep' in sys.argv:
    subprocess.run([sys.executable, '-B', os.path.join(root, 'Olympiad_Test', 'replay_olympiad.py')], check=True)
if '--deep' in sys.argv:
    with tempfile.TemporaryDirectory() as d:
        with zipfile.ZipFile(arch) as z: z.extractall(d)
        subprocess.run([sys.executable, '-B', 'verify_save.py', '--replay'], cwd=d, check=True)
    print("Archived V103 master: own replay passed")
