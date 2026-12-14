"""Verify this repository against the archived save points it was rebuilt from. Standard library only.

    python tools/verify.py            every archived file is present, byte for byte, in the current commit
    python tools/verify.py --history  also checks that every save point tag exists and holds its folder
    python tools/verify.py --replay   also re-runs the BMO1 2026/27 olympiad replay (under a minute)

tools/original_manifest.tsv.gz lists all 7,821 members (7,537 files and 284 nested zips) of the 221 nested zips in
Shape_of_a_Problem_NewChat_Master.zip, with their SHA-256 and where each one went:
  file          stored at repo_path unchanged
  gzipped       stored at repo_path as gzip (files over 5 MB); the check decompresses it
  duplicate     same content as repo_path, stored once
  unpacked      a nested zip (Qwen kit, result pack) unpacked in place at repo_path
  zip-replaced  an earlier save point's archive, now that save point's folder and tag
"""
import csv, gzip, hashlib, io, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUIDE_SHA256 = 'b868ce2f2646830c5e9b537633d73d6d084d5b5b53c30a36ffca8f810cbdab8c'   # recorded at V63; unchanged since

def git(*a):
    return subprocess.run(['git', *a], cwd=ROOT, check=True, capture_output=True).stdout

def sha(b): return hashlib.sha256(b).hexdigest()

rows = list(csv.DictReader(io.TextIOWrapper(gzip.open(os.path.join(ROOT, 'tools', 'original_manifest.tsv.gz')), encoding='utf-8'), delimiter='\t'))

# content of every file in the current commit (as committed, not as in the working tree)
listing = git('ls-tree', '-r', '-z', 'HEAD').split(b'\0')
blobs = {}
for entry in filter(None, listing):
    meta, path = entry.split(b'\t', 1); blobs[path.decode()] = meta.split()[2].decode()
proc = subprocess.Popen(['git', 'cat-file', '--batch'], cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
have, content_of_path = set(), {}
for path, oid in blobs.items():
    proc.stdin.write(oid.encode() + b'\n'); proc.stdin.flush()
    size = int(proc.stdout.readline().split()[2]); data = proc.stdout.read(size); proc.stdout.read(1)
    forms = {sha(data)}                       # raw bytes (some archived files were already .gz)
    if path.endswith('.gz'):
        try: forms.add(sha(gzip.decompress(data)))   # files gzipped for this repository
        except OSError: pass
    have |= forms; content_of_path[path] = forms
proc.stdin.close(); proc.wait()

missing = [r for r in rows if r['action'] in ('file', 'gzipped', 'duplicate') and r['sha256'] not in have]
wrong_place = [r for r in rows if r['action'] in ('file', 'gzipped') and r['sha256'] not in content_of_path.get(r['repo_path'], ())]
assert not missing, f"{len(missing)} archived files missing, e.g. {missing[0]['zip']}:{missing[0]['member_path']}"
assert not wrong_place, f"{len(wrong_place)} files differ from the archive, e.g. {wrong_place[0]['repo_path']}"
unpacked = {r['repo_path'] for r in rows if r['action'] == 'unpacked'}
assert all(any(p.startswith(u + '/') for p in blobs) for u in unpacked), 'an unpacked package folder is missing'
assert GUIDE_SHA256 in content_of_path.get('RESEARCH_STRATEGY_GUIDE.md', ()), 'the research strategy guide has changed'
n_files = sum(1 for r in rows if r['action'] in ('file', 'gzipped', 'duplicate'))
print(f"Verified: all {n_files} archived files ({len({r['sha256'] for r in rows if r['action'] in ('file', 'gzipped', 'duplicate')})} distinct) "
      f"are in HEAD byte for byte; {len(unpacked)} nested packages unpacked, {sum(1 for r in rows if r['action'] == 'zip-replaced')} save point archives replaced by history; strategy guide unchanged")

if '--history' in sys.argv:
    tags = set(git('tag').decode().split())
    targets = {r['repo_path'].split('/')[1] for r in rows if r['action'] == 'zip-replaced' and r['repo_path'].startswith('versions/')}
    assert targets <= tags, f'missing tags: {sorted(targets - tags)}'
    for t in sorted(tags):
        assert git('ls-tree', '--name-only', t, f'versions/{t}/').strip(), f'tag {t} lacks versions/{t}/'
    print(f'Verified history: {len(tags)} save point tags, each holding its own folder; every replaced archive has its tag')

if '--replay' in sys.argv:
    subprocess.run([sys.executable, '-B', os.path.join(ROOT, 'olympiad', 'BMO1_2026_27', 'replay_olympiad.py')], check=True)
